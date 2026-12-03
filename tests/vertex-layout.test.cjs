const assert=require('node:assert/strict');
const {vertexLayout}=require('../web/vertex-layout.cjs');
const oracle=require('../reverse/evidence/vertex-layout-machine-code.json');
for(const row of oracle.cases){const actual=vertexLayout(row.flags);assert.equal(actual.stride,row.stride);assert.deepEqual(actual.offsets,row.offsets);}
console.log(`Passed ${oracle.cases.length} original-instruction vertex layouts (stride and 23 offsets).`);
