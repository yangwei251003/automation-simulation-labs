const $ = (id) => document.getElementById(id);
const topics = [
  [
    "lights",
    "流水与闪烁",
    "黄蓝紫每两秒切换，红灯每半秒翻转。拖到 2 秒前后，比较两个节拍。",
    "plc/sequenced-lights/Main.xml",
  ],
  [
    "count",
    "双位计数",
    "低电平按下。观察连续两次采样、长按重复、两键同时按下时的清零优先。",
    "mcu/8051-two-digit-counter",
  ],
  [
    "traffic",
    "交通相位",
    "用同一条时间轴检查东西、南北两组灯，特别留意 10、13、23 和 26 秒。",
    "plc/traffic-lights/Main.xml",
  ],
  [
    "frames",
    "双路帧号",
    "每 125 ms 一个脉冲。分别启停两路，停止的一路退回帧 0，另一条继续。",
    "plc/frame-counters/Main.xml",
  ],
  [
    "pwm",
    "电机 PWM",
    "调占空比和假设转速，比较编码器一个采样窗的整数脉冲与 LCD 读数。",
    "mcu/motor-pwm/main.c",
  ],
  [
    "bus",
    "三节点通信",
    "切换在线、断开和错校验，逐帧查看地址确认、数据校验与灯状态。",
    "mcu/rs485/protocol_model.py",
  ],
  [
    "heart",
    "点阵预测",
    "先选中你认为会翻转的格子。按从左到右 bit7 至 bit0、从上到下 P2.0 至 P2.7 观察。",
    "mcu/heart-matrix/main.c",
  ],
  ["./mcu/8051-led-chaser/simulation/report/#predict", "采样猜值"],
  ["./plc/water/WaterSimulation.html", "水系统叠图"],
];
const hex = (x) => "0x" + x.toString(16).toUpperCase().padStart(2, "0");
const list = (n, fn) => Array.from({ length: n }, (_, i) => fn(i));
const cells = (pairs) =>
  '<div class="cells">' +
  pairs.map(([label, v]) => `<div>${label}<b>${v}</b></div>`).join("") +
  "</div>";
let timer;
function show() {
  clearInterval(timer);
  const k = Math.max(
    0,
    topics.findIndex((x) => x[0] === location.hash.slice(1) && x[2]),
  );
  const [id, title, lead, path] = topics[k];
  document.querySelector("nav").innerHTML = topics
    .map(
      ([key, name], i) =>
        `<a href="${key.startsWith(".") ? key : "#" + key}" ${k === i ? 'aria-current="page"' : ""}>0${i + 1}　${name}</a>`,
    )
    .join("");
  $("tag").textContent =
    `LAB　0${k + 1}　/　${path.startsWith("plc") ? "PLC" : "8051"}`;
  document.querySelector("h1").textContent = title;
  $("lead").textContent = lead;
  $("source").href =
    "https://github.com/yangwei251003/automation-simulation-labs/" +
    (path.includes(".") ? "blob" : "tree") +
    "/main/" +
    path;
  $("scope").textContent =
    "按源码推演的理想时序，未计 PLC 扫描和通信延迟。播放速度仅供观察。";
  if (k < 4) timeline(id);
  else ({ pwm, bus, heart })[id]();
}
function sample(t, mode) {
  let v = mode === "roll" ? 99 : 0,
    clear = 0,
    repeat = 0,
    add = 0;
  const table = [192, 249, 164, 176, 153, 146, 130, 248, 128, 144];
  let a, c;
  for (let i = 0; i <= t; i++) {
    a = +(i < 2 || i > 16);
    c = +(mode !== "reset" || i < 8 || i > 10);
    if (!c) {
      if (clear < 2 && ++clear === 2) v = 0;
      repeat = add = 0;
    } else {
      clear = 0;
      if (a) repeat = add = 0;
      else if (repeat) repeat--;
      else if (++add >= 2) {
        v = (v + 1) % 100;
        repeat = 9;
        add = 1;
      }
    }
  }
  return [a, c, v, hex(table[Math.floor(v / 10)]), hex(table[v % 10])];
}
function timeline(id) {
  const count = id === "count",
    fan = id === "frames",
    traffic = id === "traffic";
  const max = traffic ? 26 : fan ? 16 : count ? 19 : 12,
    dt = traffic ? 1000 : fan ? 125 : count ? 10 : 500;
  let at = count ? 3 : fan ? 1 : traffic ? 10 : 4,
    mode = "reset",
    start = [0, 0],
    stop = [null, null];
  $("exp").innerHTML =
    `<div class="row" id="config"></div><div class="panel" id="chart"></div>
 <label for="tick">观察时刻　<output id="stamp"></output></label><input id="tick" type="range" min="0" max="${max}" value="${at}">
 <div class="row"><button id="play" class="main">播放</button><button id="prev">上一步</button><button id="next">下一步</button><button id="zero">复位</button></div><p id="readout"></p>`;
  function track(label, arr) {
    let bits = "";
    for (let i = 0; i < arr.length; ) {
      let j = i + 1;
      while (j < arr.length && arr[j] === arr[i]) j++;
      const v = arr[i],
        cls =
          {
            红: "red",
            黄: "yellow",
            蓝: "blue",
            紫: "purple",
            绿: "on",
            亮: "red",
            1: "on",
          }[v] || "";
      bits += `<i class="${cls} ${traffic && i === 26 ? "tail" : ""}" style="flex:${j - i}" title="${i * dt} ms · ${v}">${v}</i>`;
      i = j;
    }
    return `<div class="line"><span>${label}</span><div class="track">${bits}<em style="left:${(100 * (at + 0.5)) / arr.length}%"></em></div></div>`;
  }
  if (count) {
    $("config").innerHTML =
      '<label>输入向量 <select id="vector"><option value="reset">同时按下</option><option value="hold">长按累加</option><option value="roll">99 回卷</option></select></label>';
    $("vector").onchange = (e) => {
      mode = e.target.value;
      seek(3);
    };
    $("scope").textContent =
      "使用固件共阳段码。以 10 ms 为名义循环，展示每次执行后的 P0 十位、P2 个位。延时受晶振与编译影响。";
  }
  if (fan) {
    $("config").innerHTML =
      '<button id="fa">停止风扇</button><button id="fb">停止第二路</button>';
    ["fa", "fb"].forEach(
      (b, j) =>
        ($(b).onclick = () => {
          if (stop[j] === null) stop[j] = at;
          else {
            start[j] = at;
            stop[j] = null;
          }
          paint();
        }),
    );
    $("scope").textContent =
      "复现两路计数逻辑，风扇为示意图。启停用于在当前时刻重新设定该通道的起点或停止点。";
  }
  function paint() {
    $("stamp").textContent = at * dt + " ms";
    $("tick").value = at;
    const seq = (fn) => list(max + 1, fn);
    let html = "",
      desc = "";
    if (count) {
      const data = seq((t) => sample(t, mode)),
        row = data[at];
      html =
        cells([
          ["count", row[2]],
          ["P0", row[3]],
          ["P2", row[4]],
        ]) +
        ["加 P1.0", "清 P1.1", "count", "P0", "P2"]
          .map((k, j) =>
            track(
              k,
              data.map((r) => r[j]),
            ),
          )
          .join("");
      desc =
        "20 ms 首次读到按下，30 ms 第二次才加一。" +
        (mode === "reset"
          ? "80 ms 清零键也按下，90 ms 清零。"
          : "持续按住，跨过 9 轮等待后再增加。");
    } else if (fan) {
      const channels = [0, 1].map((j) =>
        seq((t) =>
          t < start[j] || (stop[j] !== null && t >= stop[j])
            ? 0
            : (t - start[j]) % 4,
        ),
      );
      const [x, y] = channels.map((a) => a[at]);
      html =
        `<div class="cells"><svg viewBox="-55 -55 110 110" role="img" aria-label="风扇帧 ${x}"><g transform="rotate(${x * 30})">${list(3, (i) => `<path transform="rotate(${i * 120})" fill="#84e8c6" d="M0 0Q-38 -43 0 -49Q32 -50 0 0"/>`).join("")}</g><circle r="8" fill="#ffeab7"/></svg><div>第二路<b style="font:52px monospace;color:#8aeac4">0${y}</b></div></div>` +
        track("风扇 " + x, channels[0]) +
        track("二路 " + y, channels[1]);
      ["fa", "fb"].forEach(
        (b, j) =>
          ($(b).textContent =
            (stop[j] === null ? "停止" : "启动") + (j ? "第二路" : "风扇")),
      );
      desc = "两路共用一个时基，各自独立计数。第 4 个脉冲回到 0。";
    } else {
      const a = seq((t) =>
        traffic
          ? t % 26 < 10
            ? "绿"
            : t < 13
              ? "黄"
              : "红"
          : ["黄", "蓝", "紫"][Math.floor(t / 4) % 3],
      );
      const b = seq((t) =>
        traffic
          ? t % 26 < 13
            ? "红"
            : t < 23
              ? "绿"
              : "黄"
          : t % 2
            ? "灭"
            : "亮",
      );
      const n = traffic ? ["东西", "南北"] : ["流水灯", "红灯"];
      html =
        cells([
          [n[0], a[at]],
          [n[1], b[at]],
        ]) +
        track(n[0], a) +
        track(n[1], b);
      desc = traffic
        ? "相位边界　0 → 10 → 13 → 23 → 26 秒。最后一格显示下一周期首秒。"
        : "运行绿灯常亮。0、2、4 秒切色，红灯每 0.5 秒翻转，6 秒回到第一组。";
    }
    const ticks = traffic
      ? [0, 10, 13, 23, 26]
      : fan
        ? [0, 4, 8, 12, 16]
        : count
          ? [0, 3, 9, 13, 19]
          : [0, 4, 8, 12];
    const axis = ticks
      .map(
        (t) =>
          `<span style="left:${(100 * (t + 0.5)) / (max + 1)}%">${dt >= 500 ? (t * dt) / 1000 : t * dt}</span>`,
      )
      .join("");
    $("chart").innerHTML =
      html +
      `<div class="line"><span>${dt >= 500 ? "秒" : "ms"}</span><div class="axis">${axis}</div></div>`;
    $("readout").textContent = desc;
  }
  function pause() {
    clearInterval(timer);
    timer = null;
    $("play").textContent = "播放";
  }
  function seek(t) {
    pause();
    at = Math.max(0, Math.min(t, max));
    paint();
  }
  $("prev").onclick = () => seek(at - 1);
  $("next").onclick = () => seek(at + 1);
  $("zero").onclick = () => {
    start = [0, 0];
    stop = [null, null];
    seek(0);
  };
  $("tick").oninput = (e) => seek(+e.target.value);
  pause();
  $("play").onclick = () => {
    if (timer) return pause();
    if (at === max) seek(0);
    $("play").textContent = "暂停";
    timer = setInterval(
      () => {
        at++;
        paint();
        if (at === max) pause();
      },
      Math.max(dt, 300),
    );
  };
  paint();
}

function pwm() {
  $("exp").innerHTML =
    `<label>占空比 <output id="pct"></output><input type="range" id="duty" min="0" max="100" value="50"></label>
 <label>假设恒定转速（rpm）<input type="range" id="speed" min="0" max="100020" step="1" value="1480"></label>
 <div class="panel" id="meter"></div><button id="save" class="main">记下本次读数</button><div id="logs"></div>`;
  $("scope").textContent =
    "每周期 200 tick。编码器按固件的每脉冲 30 rpm 换算，假定采样窗从零相位开始，向下取整。转速为独立输入，未建立电机负载模型。";
  let record = "";
  function draw() {
    const rpm = +$("speed").value,
      n = Math.floor(rpm / 30),
      read = n > 3333 ? "OVER" : n * 30,
      delta = n > 3333 ? "超量程" : n * 30 - rpm + " rpm";
    const duty = +$("duty").value;
    $("pct").textContent = duty + "% · 导通 " + duty * 2 + " / 200 tick";
    $("meter").innerHTML =
      `<div class="track" style="background:repeating-linear-gradient(to right,#74e1be 0% ${duty / 4}%,#395662 ${duty / 4}% 25%)"></div>` +
      cells([
        ["理论 rpm", rpm],
        ["整数脉冲", n],
        ["LCD rpm", read],
        ["读数偏差", delta],
      ]);
    record = `${duty}%　理论 ${rpm} → 仪表 ${read}　${delta}`;
  }
  $("save").onclick = () => {
    const p = document.createElement("p");
    p.textContent = record;
    $("logs").prepend(p);
    if ($("logs").children.length > 10) $("logs").lastChild.remove();
  };
  $("speed").oninput = $("duty").oninput = draw;
  draw();
}
function packets(addr, cmd, fault) {
  const rows = [],
    a = "0" + addr,
    add = (master, frame, slave, lit = false) =>
      rows.push({ master, frame, slave, lit });
  for (let i = 1; i <= 3; i++) {
    add(
      "寻址 " + i + "/3",
      a + " · 第九位 1",
      fault === "offline" ? "离线" : "地址匹配",
    );
    if (fault !== "offline") break;
    if (i === 3) {
      add("超时退出", "无应答", "离线");
      return rows;
    }
  }
  add("已确认地址", a + " · 第九位 0", "回送地址");
  const byte = (b) => hex(b).slice(2);
  const data = [1, cmd, fault === "bad" ? 254 : 1 ^ cmd],
    fail = data.reduce((a, b) => a ^ b) !== 0;
  add("发命令", data.map(byte).join(" "), fail ? "校验失败" : "校验通过");
  if (fail) {
    add("收到拒绝", "F0", "保持原状态");
    return rows;
  }
  add("收到确认", "0F", cmd ? "点亮" : "熄灭", !!cmd);
  if (cmd) {
    add(
      "接收状态",
      "03 23 " + byte(48 + addr) + " 23 " + byte(3 ^ (48 + addr)),
      "发送状态",
      true,
    );
    add("确认状态", "0F", "完成", true);
  }
  return rows;
}
function bus() {
  $("exp").innerHTML =
    `<div class="row"><select aria-label="目标" id="addr"><option value="1">从站 1</option><option value="2">从站 2</option></select><select aria-label="命令" id="cmd"><option value="1">开灯</option><option value="0">关灯</option></select><select aria-label="故障" id="fault"><option value="">正常</option><option value="offline">地址无响应</option><option value="bad">校验字节错误</option></select><button id="step">下一帧 →</button></div><div id="frame" class="panel"></div><div class="log" id="frames"></div>`;
  $("scope").innerHTML =
    '按列阅读主站、总线十六进制字节、从站。每次从两灯熄灭开始。错校验按 <a href="./mcu/rs485/slave1/main.c">从站源码</a> 返回 F0，此处停在首个拒绝帧。未模拟电气层。';
  function run() {
    const a = +$("addr").value,
      rows = packets(a, +$("cmd").value, $("fault").value);
    let n = 0;
    $("frames").innerHTML = rows
      .map(
        (r, i) =>
          `<button><span>${i + 1}　${r.master}</span><code>${r.frame}</code><span>${r.slave}</span></button>`,
      )
      .join("");
    function pick(i) {
      n = i;
      Array.from($("frames").children).forEach((b, j) => {
        b.onclick = () => pick(j);
        b.setAttribute("aria-pressed", String(j === i));
      });
      $("frame").innerHTML =
        cells([
          ["主站", rows[i].master],
          ...[1, 2].map((j) => [
            "从站 " + j,
            j !== a ? "未选中" : rows[i].slave,
          ]),
        ]) +
        `S1 · ${a === 1 && rows[i].lit ? "亮" : "灭"}　S2 · ${a === 2 && rows[i].lit ? "亮" : "灭"}`;
    }
    $("step").onclick = () => pick((n + 1) % rows.length);
    pick(0);
  }
  $("addr").onchange = $("cmd").onchange = $("fault").onchange = run;
  run();
}
function heart() {
  const heart = [0, 102, 255, 255, 126, 60, 24, 0],
    corner = [128, 128, 224, 0, 0, 0, 0, 0];
  let turn = 0;
  function ask() {
    const r = (2 + turn * 3) % 8,
      b = (7 + turn * 5) % 8,
      a = turn % 2 ? heart : corner,
      idx = r * 8 + 7 - b;
    $("exp").innerHTML =
      `<div id="matrix" class="panel"><b>${turn % 2 ? "爱心" : "方向测试"} · 第 ${r + 1} 行，翻转 bit${b}</b><br>P2 = ${hex(255 ^ (1 << r))}　数据 ${hex(a[r])} XOR ${hex(1 << b)}
  <div class="grid8">${list(64, (i) => `<button aria-label="第${(i >> 3) + 1}行第${(i % 8) + 1}列" class="${a[i >> 3] & (128 >> i % 8) ? "lit" : ""}"></button>`).join("")}</div>
  <div id="answer" role="status">选择会变化的格子。</div></div><button id="another">换一题</button>`;
    const buttons = document.querySelectorAll(".grid8 button");
    buttons.forEach(
      (el, i) =>
        (el.onclick = () => {
          if (i !== idx) {
            $("answer").textContent = "再试试，行选低有效，每行从 bit7 开始。";
            return;
          }
          el.classList.toggle("lit");
          el.classList.add("target");
          $("answer").textContent =
            `正确！第 ${r + 1} 行第 ${8 - b} 列，翻转后为 ${hex(a[r] ^ (1 << b))}。`;
          buttons.forEach((x) => (x.onclick = null));
        }),
    );
    $("another").onclick = () => {
      turn++;
      ask();
    };
  }
  $("scope").textContent =
    "取自固件 heart 和 corner 数组。演示逻辑列序，硬件实际方向取决于布线。";
  ask();
}
addEventListener("hashchange", show);
show();
