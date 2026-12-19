"""
Industrial HMI Monitor - Commercial Prototype
Device: Delta DOP-107EV via Modbus TCP
Default mapping:
  Temperature: Holding Register offset 0, raw / 10
  Auto/Manual: Coil offset 2048

IMPORTANT:
- PLC must retain all safety interlocks and permissives.
- Writes are disabled unless ENABLE_WRITES=true is set in the environment.
- Verify register mapping, scaling and coil polarity on the actual machine.
"""

import os
import time
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st
from pymodbus.client import ModbusTcpClient

APP_TITLE = "Industrial HMI Monitor"
DB_PATH = Path(os.getenv("HMI_DB_PATH", str(Path.home() / "Documents" / "Delta_HMI_Logs" / "industrial_hmi.db")))
ENABLE_WRITES = os.getenv("ENABLE_WRITES", "false").strip().lower() in ("1", "true", "yes")
DEFAULT_IP = os.getenv("HMI_IP", "192.168.10.222")
DEFAULT_PORT = int(os.getenv("HMI_PORT", "502"))
DEFAULT_UNIT = int(os.getenv("HMI_UNIT_ID", "1"))
DEFAULT_TEMP_REGISTER = int(os.getenv("TEMP_REGISTER", "0"))
DEFAULT_COIL_ADDRESS = int(os.getenv("MODE_COIL_ADDRESS", "2048"))
DEFAULT_TEMP_DIVISOR = float(os.getenv("TEMP_DIVISOR", "10"))
POLL_SECONDS = max(1, int(os.getenv("POLL_SECONDS", "2")))
MODBUS_TIMEOUT = max(1, int(os.getenv("MODBUS_TIMEOUT", "2")))
MAX_RETRIES = max(1, int(os.getenv("MODBUS_RETRIES", "2")))

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def db_connect():
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    return con


def init_db():
    with db_connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS samples (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                device_ip TEXT NOT NULL,
                temperature REAL,
                raw_temperature INTEGER,
                mode_coil INTEGER,
                comm_ok INTEGER NOT NULL,
                response_ms REAL,
                message TEXT
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS alarms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                alarm_code TEXT NOT NULL,
                message TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,
                acknowledged INTEGER NOT NULL DEFAULT 0,
                acknowledged_by TEXT,
                acknowledged_at TEXT
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                operator TEXT NOT NULL,
                action TEXT NOT NULL,
                requested_value TEXT,
                readback_value TEXT,
                result TEXT NOT NULL,
                details TEXT
            )
        """)


class ModbusManager:
    """Serializes access to one Modbus TCP connection and reconnects as needed."""

    def __init__(self):
        self.client = None
        self.lock = threading.RLock()
        self.connected = False
        self.last_error = "Not connected"
        self.last_success = None
        self.failure_count = 0
        self.success_count = 0
        self.last_response_ms = None

    def disconnect(self):
        with self.lock:
            if self.client is not None:
                try:
                    self.client.close()
                except Exception:
                    pass
            self.client = None
            self.connected = False

    def connect(self, ip, port):
        with self.lock:
            if self.client is not None and self.connected:
                return True
            self.disconnect()
            try:
                self.client = ModbusTcpClient(
                    host=ip,
                    port=int(port),
                    timeout=MODBUS_TIMEOUT,
                    retries=0,
                )
                self.connected = bool(self.client.connect())
                if not self.connected:
                    self.last_error = "TCP connection failed"
                    self.failure_count += 1
                return self.connected
            except Exception as exc:
                self.connected = False
                self.last_error = str(exc)
                self.failure_count += 1
                return False

    def read_snapshot(self, ip, port, unit, temp_register, coil_address, divisor):
        with self.lock:
            for attempt in range(MAX_RETRIES):
                start = time.perf_counter()
                try:
                    if not self.connect(ip, port):
                        raise ConnectionError(self.last_error)

                    rr = self.client.read_holding_registers(
                        address=int(temp_register), count=1, device_id=int(unit)
                    )
                    if rr.isError():
                        raise RuntimeError(f"Temperature register read error: {rr}")

                    cr = self.client.read_coils(
                        address=int(coil_address), count=1, device_id=int(unit)
                    )
                    if cr.isError():
                        raise RuntimeError(f"Mode coil read error: {cr}")

                    raw = int(rr.registers[0])
                    mode = bool(cr.bits[0])
                    temperature = raw / float(divisor)
                    elapsed = (time.perf_counter() - start) * 1000

                    if not (-100 <= temperature <= 500):
                        raise ValueError(f"Implausible temperature value: {temperature}")

                    self.connected = True
                    self.last_error = ""
                    self.last_success = utc_now()
                    self.last_response_ms = round(elapsed, 1)
                    self.success_count += 1
                    return {
                        "ok": True,
                        "temperature": temperature,
                        "raw": raw,
                        "mode": mode,
                        "response_ms": self.last_response_ms,
                        "message": "Communication healthy",
                    }
                except Exception as exc:
                    self.last_error = str(exc)
                    self.failure_count += 1
                    self.connected = False
                    try:
                        if self.client:
                            self.client.close()
                    except Exception:
                        pass
                    self.client = None
                    if attempt + 1 < MAX_RETRIES:
                        time.sleep(0.25)

            return {
                "ok": False,
                "temperature": None,
                "raw": None,
                "mode": None,
                "response_ms": None,
                "message": self.last_error or "Communication failed",
            }

    def write_mode(self, ip, port, unit, coil_address, desired):
        with self.lock:
            try:
                if not self.connect(ip, port):
                    raise ConnectionError(self.last_error)
                wr = self.client.write_coil(
                    address=int(coil_address),
                    value=bool(desired),
                    device_id=int(unit),
                )
                if wr.isError():
                    raise RuntimeError(f"Write failed: {wr}")

                time.sleep(0.15)
                rr = self.client.read_coils(
                    address=int(coil_address), count=1, device_id=int(unit)
                )
                if rr.isError():
                    raise RuntimeError(f"Read-back failed: {rr}")
                readback = bool(rr.bits[0])
                if readback != bool(desired):
                    raise RuntimeError(
                        f"Read-back mismatch: requested {bool(desired)}, got {readback}"
                    )
                self.last_success = utc_now()
                self.last_error = ""
                return True, readback, "Write accepted and read-back verified"
            except Exception as exc:
                self.last_error = str(exc)
                self.connected = False
                try:
                    if self.client:
                        self.client.close()
                except Exception:
                    pass
                self.client = None
                return False, None, str(exc)


@st.cache_resource
def get_modbus_manager():
    return ModbusManager()


def save_sample(ip, snap):
    with db_connect() as con:
        con.execute(
            """INSERT INTO samples
               (timestamp, device_ip, temperature, raw_temperature, mode_coil,
                comm_ok, response_ms, message)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                utc_now(), ip, snap.get("temperature"), snap.get("raw"),
                None if snap.get("mode") is None else int(snap["mode"]),
                int(snap["ok"]), snap.get("response_ms"), snap.get("message", "")
            ),
        )


def audit_event(operator, action, requested, readback, result, details=""):
    with db_connect() as con:
        con.execute(
            """INSERT INTO audit
               (timestamp, operator, action, requested_value, readback_value, result, details)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (utc_now(), operator, action, str(requested), str(readback), result, details),
        )


def update_alarm(code, message, active):
    with db_connect() as con:
        row = con.execute(
            "SELECT id FROM alarms WHERE alarm_code=? AND active=1 ORDER BY id DESC LIMIT 1",
            (code,),
        ).fetchone()
        if active and row is None:
            con.execute(
                "INSERT INTO alarms (timestamp, alarm_code, message, active) VALUES (?, ?, ?, 1)",
                (utc_now(), code, message),
            )
        elif not active and row is not None:
            con.execute("UPDATE alarms SET active=0 WHERE id=?", (row[0],))


def load_frame(query, params=()):
    with db_connect() as con:
        return pd.read_sql_query(query, con, params=params)


def acknowledge_alarm(alarm_id, operator):
    with db_connect() as con:
        con.execute(
            """UPDATE alarms SET acknowledged=1, acknowledged_by=?, acknowledged_at=?
               WHERE id=?""",
            (operator, utc_now(), int(alarm_id)),
        )


init_db()
st.set_page_config(page_title=APP_TITLE, page_icon="🏭", layout="wide")

st.title("🏭 Industrial HMI Monitor")
st.caption("Delta DOP-107EV · Modbus TCP · Monitoring and supervised command prototype")

with st.sidebar:
    st.header("Device configuration")
    ip = st.text_input("HMI IP address", DEFAULT_IP)
    port = st.number_input("TCP port", min_value=1, max_value=65535, value=DEFAULT_PORT)
    unit = st.number_input("Unit ID", min_value=0, max_value=255, value=DEFAULT_UNIT)
    temp_register = st.number_input("Temperature register offset", min_value=0, value=DEFAULT_TEMP_REGISTER)
    coil_address = st.number_input("Mode coil offset", min_value=0, value=DEFAULT_COIL_ADDRESS)
    divisor = st.number_input("Temperature divisor", min_value=0.001, value=DEFAULT_TEMP_DIVISOR)
    st.divider()
    st.write("**Command status**")
    if ENABLE_WRITES:
        st.success("Writes enabled by environment setting")
    else:
        st.warning("Writes disabled. Monitoring only.")
    st.caption("To enable after commissioning: set ENABLE_WRITES=true and restart the app.")
    st.caption(f"Database: {DB_PATH}")

manager = get_modbus_manager()


@st.fragment(run_every=f"{POLL_SECONDS}s")
def live_panel():
    snap = manager.read_snapshot(
        ip, port, unit, temp_register, coil_address, divisor
    )
    save_sample(ip, snap)

    if snap["ok"]:
        temp = snap["temperature"]
        update_alarm("TEMP_HIGH", f"High temperature: {temp:.1f} °C", temp >= st.session_state.get("high_limit", 40.0))
        update_alarm("TEMP_LOW", f"Low temperature: {temp:.1f} °C", temp <= st.session_state.get("low_limit", 5.0))

    c1, c2, c3, c4 = st.columns(4)
    if snap["ok"]:
        c1.metric("Temperature", f'{snap["temperature"]:.1f} °C')
        c2.metric("Raw register", str(snap["raw"]))
        c3.metric("Mode coil", "ON" if snap["mode"] else "OFF")
        c4.metric("Response time", f'{snap["response_ms"]:.1f} ms')
        st.success("Modbus communication healthy")
    else:
        c1.metric("Temperature", "STALE / UNAVAILABLE")
        c2.metric("Raw register", "—")
        c3.metric("Mode coil", "UNKNOWN")
        c4.metric("Response time", "—")
        st.error(f"Communication fault: {snap['message']}")

    st.caption(
        f"Last successful communication: {manager.last_success or 'Never'} · "
        f"Successful reads: {manager.success_count} · "
        f"Failures: {manager.failure_count}"
    )

    st.subheader("Temperature alarm limits")
    a, b = st.columns(2)
    with a:
        st.number_input("High alarm (°C)", value=float(st.session_state.get("high_limit", 40.0)), key="high_limit")
    with b:
        st.number_input("Low alarm (°C)", value=float(st.session_state.get("low_limit", 5.0)), key="low_limit")
    if st.session_state.get("low_limit", 5.0) >= st.session_state.get("high_limit", 40.0):
        st.warning("Low alarm must be lower than high alarm.")

    st.subheader("Supervised Auto / Manual command")
    operator = st.text_input("Operator name", key="operator_name", placeholder="Enter operator name")
    current_mode = snap.get("mode")
    mode_text = "AUTO (coil ON)" if current_mode is True else "MANUAL (coil OFF)" if current_mode is False else "UNKNOWN"
    st.write(f"Current coil state: **{mode_text}**")
    left, right = st.columns(2)
    with left:
        if st.button("Request AUTO", disabled=(not ENABLE_WRITES or not snap["ok"] or not operator.strip()), use_container_width=True):
            ok, rb, msg = manager.write_mode(ip, port, unit, coil_address, True)
            audit_event(operator.strip(), "REQUEST_AUTO", True, rb, "SUCCESS" if ok else "FAILED", msg)
            st.success(msg) if ok else st.error(msg)
            st.rerun()
    with right:
        if st.button("Request MANUAL", disabled=(not ENABLE_WRITES or not snap["ok"] or not operator.strip()), use_container_width=True):
            ok, rb, msg = manager.write_mode(ip, port, unit, coil_address, False)
            audit_event(operator.strip(), "REQUEST_MANUAL", False, rb, "SUCCESS" if ok else "FAILED", msg)
            st.success(msg) if ok else st.error(msg)
            st.rerun()

    st.caption("The ON=AUTO / OFF=MANUAL convention is an assumption. Confirm the actual PLC logic before enabling writes.")


live_panel()

st.divider()
tab1, tab2, tab3 = st.tabs(["📈 Trends", "🚨 Alarms", "🧾 Audit trail"])

with tab1:
    st.subheader("Historical temperature")
    hours = st.selectbox("Time range", [1, 6, 12, 24, 72, 168], index=3, format_func=lambda x: f"Last {x} hours")
    cutoff = datetime.now(timezone.utc).timestamp() - hours * 3600
    cutoff_iso = datetime.fromtimestamp(cutoff, timezone.utc).isoformat(timespec="seconds")
    hist = load_frame(
        "SELECT timestamp, temperature, comm_ok FROM samples WHERE timestamp >= ? ORDER BY id",
        (cutoff_iso,),
    )
    if not hist.empty:
        hist["timestamp"] = pd.to_datetime(hist["timestamp"], errors="coerce")
        hist = hist.dropna(subset=["timestamp"])
        st.line_chart(hist.set_index("timestamp")["temperature"])
        st.caption(f"{len(hist)} stored samples. Communication-failed records have blank temperature.")
        st.download_button("Download temperature CSV", hist.to_csv(index=False).encode("utf-8"), "temperature_history.csv", "text/csv")
    else:
        st.info("No historical samples in this time range yet.")

with tab2:
    st.subheader("Alarm history")
    alarms = load_frame(
        "SELECT id, timestamp, alarm_code, message, active, acknowledged, acknowledged_by "
        "FROM alarms ORDER BY id DESC LIMIT 500"
    )
    if alarms.empty:
        st.info("No alarms recorded.")
    else:
        st.dataframe(alarms, use_container_width=True, hide_index=True)
        unack = alarms[(alarms["active"] == 1) & (alarms["acknowledged"] == 0)]
        if not unack.empty:
            st.warning(f"{len(unack)} active alarm(s) awaiting acknowledgement.")
            choices = {f'#{int(row.id)} - {row.message}': int(row.id) for row in unack.itertuples()}
            selected = st.selectbox("Select alarm to acknowledge", list(choices.keys()))
            ack_operator = st.text_input("Acknowledged by", key="ack_operator")
            if st.button("Acknowledge selected alarm", disabled=not ack_operator.strip()):
                acknowledge_alarm(choices[selected], ack_operator.strip())
                audit_event(ack_operator.strip(), "ACKNOWLEDGE_ALARM", choices[selected], "", "SUCCESS")
                st.rerun()

with tab3:
    st.subheader("Operator audit trail")
    audit = load_frame(
        "SELECT timestamp, operator, action, requested_value, readback_value, result, details "
        "FROM audit ORDER BY id DESC LIMIT 1000"
    )
    if audit.empty:
        st.info("No operator actions recorded.")
    else:
        st.dataframe(audit, use_container_width=True, hide_index=True)
        st.download_button("Download audit CSV", audit.to_csv(index=False).encode("utf-8"), "operator_audit.csv", "text/csv")

st.divider()
st.caption(
    "Prototype notice: This software is not a certified safety system or a replacement for PLC/SCADA "
    "protection. Commissioning, cybersecurity review, validation and site acceptance testing are required "
    "before industrial deployment."
)
