const GraphObserver = (() => {
  const subscribers = {};

  return {

    subscribe(event, callback) {
      if (!subscribers[event]) subscribers[event] = [];
      subscribers[event].push(callback);
    },

    publish(event, data, source) {
      if (!subscribers[event]) return;
      subscribers[event].forEach(cb => cb(data, source));
    },

    clear(event) {
      if (event) {
        subscribers[event] = [];
      } else {
        Object.keys(subscribers).forEach(k => subscribers[k] = []);
      }
    }
  };
})();