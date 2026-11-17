// Web Worker: runs the simulation in the background so the page never freezes while the
// programs learn. All the work is in model.js; this file only passes messages back and forth.
importScripts("model.js");

var runner = new self.PCS.Runner(function (message) { self.postMessage(message); });
self.onmessage = function (event) { runner.handle(event.data); };
