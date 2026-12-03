const path=require('path');
const local=path.join(__dirname,'node_modules');
module.exports={mode:'production',context:__dirname,entry:'./web/main.js',output:{path:path.join(__dirname,'web'),filename:'bundle.js'},
resolve:{extensions:['.js','.ts','.cjs'],modules:[local,'node_modules']},resolveLoader:{modules:[local,'node_modules']},
module:{rules:[{test:/\.ts$/,loader:'ts-loader',options:{transpileOnly:true,configFile:path.join(__dirname,'tsconfig.json')}}]},
optimization:{minimize:false},performance:{hints:false},devtool:false};
