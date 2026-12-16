#!/usr/bin/python3
"""Prepare ossfs2 credentials at service start without copying keys to argv or disk."""
import json
import os
import re
from pathlib import Path

config = Path('/root/.aliyun/config.json')
if config.resolve() != config or config.stat().st_uid or config.stat().st_mode & 0o077:
    raise RuntimeError('unsafe credential source')
data = json.loads(config.read_bytes())
profile = next(p for p in data['profiles'] if p['name'] == data['current'])
if profile['mode'] != 'AK':
    raise RuntimeError('unexpected credential mode')
values = [profile['access_key_id'], profile['access_key_secret']]
if not all(re.fullmatch('[A-Za-z0-9+/=_-]+', v) for v in values):
    raise RuntimeError('invalid credential format')
os.umask(0o077)
conf=Path('/run/cyf-oss-read/credentials')
with conf.open('x') as f:
    f.write('--oss_access_key_id='+values[0]+'\n--oss_access_key_secret='+values[1]+'\n')
