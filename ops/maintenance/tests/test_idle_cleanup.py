#!/usr/bin/python3
import datetime
import importlib.util
from pathlib import Path
import unittest
from unittest import mock
spec=importlib.util.spec_from_file_location('idle_cleanup','/usr/local/libexec/cyf/idle_cleanup.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class IdleTests(unittest.TestCase):
    def invoke(self,hour=3,memory=2*1024**3,load=0.1,counters=((1000,700,0),(1200,880,0))):
        with mock.patch.object(m,'available_memory',return_value=memory), mock.patch.object(m.os,'cpu_count',return_value=2), mock.patch.object(m.os,'getloadavg',return_value=(load,0,0)), mock.patch.object(m,'cpu_snapshot',side_effect=counters), mock.patch.object(m.time,'sleep'):
            return m.admission(datetime.datetime(2026,11,24,hour,15))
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
    def test_installed_limits(self):
        service=Path('/etc/systemd/system/cyf-host-cleanup.service').read_text()
        limits=Path('/etc/systemd/system/system-cyfcleanup.slice').read_text()
        self.assertIn('TimeoutStartSec=45min',service)
        self.assertIn('ExecStart=/usr/bin/python3 -I -B /usr/local/libexec/cyf/idle_cleanup.py',service)
        for value in ['CPUQuota=20%','MemoryMax=512M','TasksMax=64','BlockIOReadBandwidth=/dev/vda 5242880','BlockIOWriteBandwidth=/dev/vda 2097152']:self.assertIn(value,limits)

if __name__=='__main__':unittest.main(verbosity=2)
