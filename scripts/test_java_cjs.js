// test_java_cjs.js - plain CJS, global Java, attach target
Java.perform(function () {
  console.log("[T] Java OK pid=" + Process.id + " proc=" + Java.use("android.app.ActivityThread").currentActivityThread().getProcessName());
  var C = Java.use("android.app.ActivityThread").currentActivityThread();
  console.log("[T] topActivity=" + C.getTopActivity());
});