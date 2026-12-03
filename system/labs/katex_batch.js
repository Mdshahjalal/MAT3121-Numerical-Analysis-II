const k=require('./node/node_modules/katex');const fs=require('fs');
const a=JSON.parse(fs.readFileSync(process.argv[2]));
fs.writeFileSync(process.argv[3],JSON.stringify(a.map(s=>k.renderToString(s,{displayMode:true,throwOnError:false}))));
