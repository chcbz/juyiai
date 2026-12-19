#!/usr/bin/python3
import datetime
import tempfile
import json
import importlib.util
from pathlib import Path
import unittest
from unittest import mock
spec=importlib.util.spec_from_file_location('idle_cleanup',str(Path(__file__).resolve().parents[1]/'idle_cleanup.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class IdleTests(unittest.TestCase):
    def invoke(self,hour=3,memory=2*1024**3,load=0.1,counters=((1000,700,0),(1200,880,0))):
        with mock.patch.object(m,'available_memory',return_value=memory), mock.patch.object(m.os,'cpu_count',return_value=2), mock.patch.object(m.os,'getloadavg',return_value=(load,0,0)), mock.patch.object(m,'cpu_snapshot',side_effect=counters), mock.patch.object(m.time,'sleep'):
            return m.admission(datetime.datetime(2026,11,24,hour,15))
    def test_retry_pressure_only(self):
        now=datetime.datetime(2026,12,17,3,17,23)
        with mock.patch.object(m.datetime,'datetime') as clock, mock.patch.object(m.time,'sleep') as sleep, mock.patch.object(m.time,'monotonic',return_value=10), mock.patch.object(m,'admission') as gate:
            clock.now.return_value=now
            busy=(False,'CPU busy 31%')
            gate.side_effect=[busy,busy,(True,'ok')]
            self.assertTrue(m.admit_with_retry()[0]);self.assertEqual(gate.call_count,3)
            gate.side_effect=[busy,busy,busy]
            self.assertEqual(m.admit_with_retry(),busy)
            clock.now.return_value=now.replace(hour=4,minute=57)
            gate.side_effect=[busy]
            self.assertEqual(m.admit_with_retry(),busy)
            gate.side_effect=[(False,'invalid CPU sample')]
            self.assertFalse(m.admit_with_retry()[0])
    def test_cpu_window(self):
        with mock.patch.object(m,'available_memory',return_value=2**31), mock.patch.object(m.os,'getloadavg',return_value=(0,0,0)), mock.patch.object(m,'cpu_snapshot',side_effect=[(100,50,0),(200,130,0)]), mock.patch.object(m.time,'sleep') as sleep:
            self.assertTrue(m.admission(datetime.datetime(2026,12,17,3,17))[0]);sleep.assert_called_once_with(30)
    def test_idle_night_allowed(self):self.assertTrue(self.invoke()[0])
    def test_daytime_rejected(self):self.assertFalse(self.invoke(hour=13)[0])
    def test_window_end_rejected(self):self.assertFalse(self.invoke(hour=5)[0])
    def test_low_memory_rejected(self):self.assertFalse(self.invoke(memory=1024**3-1)[0])
    def test_high_load_rejected(self):self.assertFalse(self.invoke(load=1.5)[0])
    def test_busy_cpu_rejected(self):self.assertFalse(self.invoke(counters=((1000,700,0),(1200,800,0)))[0])
    def test_iowait_rejected(self):self.assertFalse(self.invoke(counters=((1000,700,0),(1200,850,30)))[0])
    def test_bad_counters_rejected(self):self.assertFalse(self.invoke(counters=((1000,700,0),(1000,700,0)))[0])
    def test_skip_never_executes_cleaner(self):
        with mock.patch.object(m,'admission',return_value=(False,'busy')),mock.patch.object(m.os,'execv') as execute:
            self.assertEqual(m.main(),0);execute.assert_not_called()
    def test_read_error_fails_closed(self):
        with mock.patch.object(m,'admission',side_effect=OSError('fixture')),mock.patch.object(m.os,'execv') as execute:
            self.assertEqual(m.main(),0);execute.assert_not_called()
    def test_allowed_exec_preserves_service_cgroup(self):
        with mock.patch.object(m,'admission',return_value=(True,'idle')),mock.patch.object(m.os,'execv') as execute:
            m.main();execute.assert_called_once_with('/bin/bash',['/bin/bash','/home/isp/bin/clear_disk.sh','clean'])
    def test_capacity_busy_and_partial_previous(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); data=root/'data'; (data/'jia').mkdir(parents=True)
            for name in ('chat_message', 'core_log'):
                (data/'jia'/(name+'.ibd')).write_bytes(b'x'*8192)
            day=datetime.date.today().toordinal()
            prev=root/('capacity-%02d.json'%((day-1)%35))
            prev.write_text(json.dumps(dict(day=day-1,used=0,audit_table=0,binlog=10,schedule_table=42)))
            m.capacity(False,'busy',root,data)
            row=json.loads((root/('capacity-%02d.json'%(day%35))).read_text())
            self.assertFalse(row['admitted']);self.assertIsNone(row['schedule_table'])
            self.assertGreater(row['chat_table'],0)
            self.assertEqual(row['delta24hBytes'],{'audit_table':row['audit_table'],'binlog':-10})
            prev.write_text(json.dumps(dict(day=day-1,used=0,chat_table=row['chat_table'],schedule_table=None)))
            (data/'jia/task_scheduled_work.ibd').touch()
            m.capacity(True,'idle',root,data)
            row=json.loads((root/('capacity-%02d.json'%(day%35))).read_text())
            self.assertEqual(row['delta24hBytes'],{'chat_table':0})
            self.assertEqual(row['schedule_table'],0)
    def test_installed_limits(self):
        service=Path('/etc/systemd/system/cyf-host-cleanup.service').read_text()
        limits=Path('/etc/systemd/system/system-cyfcleanup.slice').read_text()
        self.assertIn('TimeoutStartSec=45min',service)
        self.assertIn('ExecStart=/usr/bin/python3 -I -B /usr/local/libexec/cyf/idle_cleanup.py',service)
        for value in ['CPUQuota=20%','MemoryMax=512M','TasksMax=64','BlockIOReadBandwidth=/dev/vda 5242880','BlockIOWriteBandwidth=/dev/vda 2097152']:self.assertIn(value,limits)

if __name__=='__main__':unittest.main(verbosity=2)
