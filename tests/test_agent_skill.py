import pathlib
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class SkillTests(unittest.TestCase):
    def test_bundled_engine(self):
        script = ROOT / "skills/royalty-waterfall/scripts/waterfall.py"
        self.assertEqual(script.read_bytes(), (ROOT / "waterfall.py").read_bytes())
        import sys
        result = subprocess.run([sys.executable, str(script), "--gross", "10000", "--fee", "20", "--advance", "1000", "--split", "Artist:70", "--split", "Label:30"], capture_output=True, text=True, check=True)
        self.assertIn("Artist: 4,900.00", result.stdout)
        self.assertIn("Label: 2,100.00", result.stdout)

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_browser_calculation(self):
        js = r"""
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const html = fs.readFileSync('docs/index.html','utf8');
const code = html.match(/<script>([\s\S]*?)<\/script>/)[1].replace(/run\(\);\s*$/, '');
const context = vm.createContext({});
vm.runInContext(code, context);
const scenarios = JSON.parse(fs.readFileSync('examples/scenarios.json', 'utf8'));
for (const [args, expected] of [
 ...scenarios.map(item => [item.input, item.expected_cents]),
 [['10000','20','1000','70'],['1000000','200000','100000','700000','490000','210000','0']],
 [['0.01','50','0','50'],['1','0','0','1','1','0','0']],
 [['0.03','50','0','50'],['3','2','0','1','1','0','0']],
 [['1','0','2','70'],['100','0','100','0','0','0','100']],
 [['0','100','10','0'],['0','0','0','0','0','0','1000']]
]) {
 context.args=args;
 const result=vm.runInContext('calculate(...args)',context);
 assert.strictEqual(JSON.stringify(Object.values(result).map(String)),JSON.stringify(expected));
}
for(const args of [['-1','20','0','70'],['1','101','0','70'],['1','20','0','NaN']]){
 context.args=args; assert.throws(()=>vm.runInContext('calculate(...args)',context));
}
"""
        subprocess.run(["node", "-e", js], cwd=ROOT, check=True)
