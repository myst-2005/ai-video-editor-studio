import { io } from "./sio.mjs";
const s = io("http://127.0.0.1:38500", { transports: ["websocket"] });
s.on("connect", () => s.emit("player:join", { pin: "000000", name: "Bot" }, (r) => { console.log("ack", JSON.stringify(r)); process.exit(0); }));
s.on("connect_error", (e) => { console.log("err", e.message); process.exit(1); });
setTimeout(() => { console.log("timeout"); process.exit(1); }, 5000);
