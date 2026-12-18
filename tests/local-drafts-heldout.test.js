const test=require('node:test'),assert=require('node:assert/strict')
const {assess}=require('./local-drafts-evaluation')
const {report,failures}=assess(require('../ui/local-drafts'))

test('bundled parser recognizes held-out navigation without guessing a different action',()=>{
 assert.equal(report.navigation.cases,38)
 assert.equal(report.navigation.wrong,0,JSON.stringify(failures.navigation))
 assert.ok(report.navigation.exact>=27,JSON.stringify(report.navigation))
})
test('unsupported or ambiguous requests cannot become commands in either planner',()=>{
 assert.equal(report.unsupported.cases,39)
 assert.equal(report.unsupported.accepted,0,JSON.stringify(failures.unsupported))
 assert.equal(report.fallback.accepted,0,JSON.stringify(failures.fallback))
})
test('literal screen writing uses a separate deterministic, bounded grammar',()=>{
 assert.equal(report.annotation.cases,13)
 assert.equal(report.annotation.wrong,0,JSON.stringify(failures.annotation))
})
