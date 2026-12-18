"""Compile the actual text-only Ollama payload builder; no network or model needed."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp) / 'fixture.cpp'
    exe = Path(tmp) / ('fixture.exe' if os.name == 'nt' else 'fixture')
    src.write_text(r'''
#include <algorithm>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
using namespace std;
string quote(const string& s){ostringstream out;out<<quoted(s);return out.str();}
#include "local_plan.h"
int main(int argc,char** argv){if(argc!=3)return 2;cout<<LocalPlan::body(argv[2],argv[1]);}
''')
    subprocess.run([os.environ.get('CXX', 'c++'), '-std=c++17', '-I', str(root/'windows'), str(src), '-o', str(exe)], check=True)
    def payload(preset, words):
        return subprocess.check_output([str(exe), preset, words], text=True)

    words = 'kindly bring up calculator then position it on the right'
    for preset, tag in [('compact', 'qwen2.5:1.5b'), ('expanded', 'qwen3.5:4b-q4_K_M')]:
        data = json.loads(payload(preset, words))
        assert data['model'] == tag and data['stream'] is False
        assert set(data) == {'model', 'stream', 'messages', 'format', 'options', 'keep_alive'} | ({'think'} if preset == 'expanded' else set())
        assert preset != 'expanded' or data['think'] is False
        assert [m['role'] for m in data['messages']] == ['system', 'user']
        assert data['messages'][1] == {'role':'user','content':words}
        assert data['format']['additionalProperties'] is False
        assert len(data['format']['properties']['steps']['items']['enum']) == 15
        assert payload(preset, '') == payload(preset, 'test!' * 57) == ''
    for unknown in ['', 'custom', 'qwen3.5:4b-q4_K_M', 'qwen3.5:cloud', 'https://example.com']:
        assert not payload(unknown, words)
print('Native local planner payloads passed: fixed tags, schema, text only, invalid inputs rejected.')
