// Text helpers, the same calls as the other apps' i18n.js, English only.
// L('{n} km away', {n:38}) fills {name} from the second argument.
(function(){
'use strict';
window.LANG = 'en';
window.LOCALE = 'en-US';
window.L = function(s, vars){ return vars ? s.replace(/\{(\w+)\}/g, function(m, k){ return vars[k] != null ? vars[k] : m; }) : s; };
window.translatePage = function(){};
})();
