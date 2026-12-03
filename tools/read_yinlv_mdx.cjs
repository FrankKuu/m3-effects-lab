// Read the source with the viewer's Warcraft III parser.
const fs = require('node:fs');
const ts = require('typescript');

require.extensions['.ts'] = (module, filename) => {
  const source = fs.readFileSync(filename, 'utf8');
  const options = {
    module: ts.ModuleKind.CommonJS,
    target: ts.ScriptTarget.ES2020,
    esModuleInterop: true,
  };
  module._compile(ts.transpileModule(source, {compilerOptions: options}).outputText, filename);
};

const Model = require('../vendor/viewer/src/parsers/mdlx/model.ts').default;
const model = new Model();
model.load(fs.readFileSync(process.argv[2]));
process.stdout.write(JSON.stringify(model, (_, value) =>
  ArrayBuffer.isView(value) ? Array.from(value) : value));
