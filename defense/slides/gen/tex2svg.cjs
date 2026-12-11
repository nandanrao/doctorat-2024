// TeX -> self-contained SVG (glyphs as paths), for Fig.math in house.py. Same MathJax as Marp.
// usage: node tex2svg.cjs '<tex>'  -> prints <svg ...>...</svg>
const {mathjax} = require('mathjax-full/js/mathjax.js');
const {TeX} = require('mathjax-full/js/input/tex.js');
const {SVG} = require('mathjax-full/js/output/svg.js');
const {liteAdaptor} = require('mathjax-full/js/adaptors/liteAdaptor.js');
const {RegisterHTMLHandler} = require('mathjax-full/js/handlers/html.js');
require('mathjax-full/js/input/tex/AllPackages.js');
const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
const doc = mathjax.document('', {InputJax: new TeX({packages: ['base', 'ams', 'color']}),
                                  OutputJax: new SVG({fontCache: 'none'})});
const node = doc.convert(process.argv[2], {display: true});
process.stdout.write(adaptor.innerHTML(node));
