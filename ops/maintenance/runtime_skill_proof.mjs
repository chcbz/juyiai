// Run the installed reader only on a private shadow journal and new empty packages/.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import { join } from 'node:path'
const [app, stateRoot, source] = process.argv.slice(2)
const { SkillInstallManager } = await import(join(app, 'codex-bridge/skill-install-manager.mjs'))
const root = join(stateRoot, 'management-v2')
const journal = JSON.parse(fs.readFileSync(join(root, 'journal.json')))
const { profileId, agentId, apiOrigin } = journal.scope
const manager = new SkillInstallManager({ profile: {profileId, agentId, codexHome:stateRoot}, stateRoot,
  wsUrl:apiOrigin.replace(/^http/, 'ws'), fetchFn() { throw Error('offline') } })
function compare(a,b) {
  const st = fs.lstatSync(a), orig = fs.lstatSync(b)
  assert.equal(st.mode, orig.mode)
  assert.notEqual(st.ino, orig.ino)
  if (st.isDirectory()) {
    const names = fs.readdirSync(a)
    assert.deepEqual(names, fs.readdirSync(b))
    for (const name of names) compare(join(a,name), join(b,name))
  } else {
    assert(st.isFile() && fs.readFileSync(a).equals(fs.readFileSync(b)))
  }
}
assert.deepEqual(fs.readdirSync(join(root,'packages')), [])
for (const key of JSON.parse(fs.readFileSync(0))) {
  assert.match(key, /^[a-f0-9]+$/)
  const skillInstallationId = journal.installations[key].target.skillInstallationId
  assert.equal(Buffer.from(skillInstallationId).toString('hex'), key)
  const rows = manager.listInstalledSkills({includeRetained:true, skillInstallationId})
  assert.equal(rows.length, 1)
  assert.equal(rows[0].active, false)
  const path = join(root,'packages',key)
  compare(path, join(source,'packages',key))
  fs.rmSync(path, {recursive:true})
}
