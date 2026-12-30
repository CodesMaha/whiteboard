// call with platform.jsiter to get value of a Promise
window.resolvePromise = function* (promise) { 
    let res = null; 
    promise.then((value) => { res = value; }); 
    while (res == null) { yield; } 
    yield res;
}
