// The tour of "Told in 1996": one step per control, in the order a reader meets them.
// Engine: tour.js (shared with the other apps). Each step sets its own scene through window.APP,
// so Back and Next work in any order.
(function(){
'use strict';
var STEPS = [
  {at:'#map', say:'The house in Palm Beach where the police case began. The gold circle counts the days since the FBI was first told about Epstein, in September 1996, until his arrest in 2019.',
    act:function(){ APP.tab('legendPane'); APP.tab('tabNow'); APP.step('police'); }},
  {at:'#play', say:'Play runs the story from 1990, one step per event: the reports, the federal case, the deal, the jail term, the arrest, and the fight over the files.'},
  {at:'#speed', say:'Change the playback speed: 1, 2, 4 or half speed.', click:true},
  {at:'#back', say:'Step back or forward one event at a time. Paused, a step shows its lines complete.'},
  {at:'#chart', say:'The timeline. Triangles are reports to the authorities; the gold band runs from the FBI report to the arrest; the red block is the jail term. Click a date to go there.'},
  {at:'#stats', say:'Running totals to the step on show. A gold dot marks a number this step changed.'},
  {at:'#card', say:'What happened, in plain words, with every source linked, and pictures where they exist.'},
  {at:'#map', say:'Green lines are the federal case: here the FBI takes it to a prosecutor, who drafts a 60-count indictment for her supervisors.',
    act:function(){ APP.step('draft'); }},
  {at:'#map', say:'White lines are custody: in July 2019 Epstein flies in from Paris, is arrested at Teterboro and taken to a federal jail in Manhattan.',
    act:function(){ APP.step('arrest'); }},
  {at:'#map', say:'These lines are logged flights: ten years of them, 1,198. Gray is commuting between his homes. Gold has a public figure aboard, pink is abroad, blue is elsewhere in the US. The buttons beside the story light one kind or route. Point at a line for its count.',
    act:function(){ APP.step('flights'); }},
  {at:'#card', say:'The public figures on the flights: flights listed, and hours in the air with Epstein. Press a name for their flights, a scan of the pilot\'s log for each, their answer, and what came after the 2008 conviction.',
    act:function(){ APP.step('politics'); }},
  {at:'#tabPeople', say:'People says what is on the record about each person, and their answer. Being named is not evidence of a crime. Click one to open the step and its sources.',
    act:function(){ APP.tab('tabPeople'); }},
  {at:'#tabDet', say:'Details shows everything about what you point at or click: here, every arrest, jail term and transfer so far.',
    act:function(){ APP.flow('arrest'); }},
  {at:'#key', say:'The legend is the layer list. Tap a kind of line or of evidence to hide it.',
    act:function(){ APP.reset(); APP.tab('legendPane'); }},
  {at:'#tools', say:'Follow keeps the camera on the story; turn it off to move the map yourself. My location shows where you are against the story\'s places.'},
  {at:'#nav', say:'Turn, tilt and zoom. Hold a button to keep going. The arrow keys pan; Shift and the arrows turn and tilt; + and - zoom.'},
  {at:'#aboutBtn', say:'Where every number comes from, and what the map leaves out on purpose.'}
];

function start(){ document.getElementById('intro').style.display = 'none'; Tour.start(STEPS, {seen:'epstein-tour-seen', done:function(){ APP.reset(); }}); }
['tourBtn', 'introTour', 'tourTop'].forEach(function(id){ document.getElementById(id).addEventListener('click', start); });
})();
