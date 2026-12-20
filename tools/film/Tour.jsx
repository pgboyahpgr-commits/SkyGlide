import React from 'react'
import {
  AbsoluteFill,
  Composition,
  Img,
  registerRoot,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion'
import scenes from './timeline.json'

const ink = '#122747',
  blue = '#164eba',
  paper = '#fffcf6',
  mint = '#9aefd3'
const center = {
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
}
const card = {
  background: paper,
  borderRadius: 27,
  boxShadow: '0 26px 60px -16px #06285b40',
}
const at = (x, y) => ({ position: 'absolute', left: x, top: y })
const ease = (f, d = 0, len = 20) =>
  1 - (1 - Math.min(1, Math.max(0, (f - d) / len))) ** 3
const fly = (f, d = 0, y = 28) => ({
  opacity: ease(f, d, 14),
  transform: 'translateY(' + y * (1 - ease(f, d, 24)) + 'px)',
})
function Logo({ size = 46, style }) {
  return (
    <Img
      src={staticFile('glide.svg')}
      style={{ width: size, height: size, ...style }}
    />
  )
}
function Wave({ f, on = true }) {
  return (
    <div style={{ ...center, height: 72, gap: 6 }}>
      {Array.from({ length: 25 }, (_, i) => (
        <div
          key={i}
          style={{
            height:
              6 +
              (on ? 1 : 0) *
                58 *
                Math.abs(Math.sin(f * 0.21 + i * 0.62)) *
                Math.sin(((i + 1) * Math.PI) / 26),
            width: 6,
            background: mint,
            borderRadius: 7,
          }}
        />
      ))}
    </div>
  )
}
function Tag({ children, style = {} }) {
  return (
    <div
      style={{
        ...center,
        background: blue,
        color: 'white',
        padding: '12px 24px',
        borderRadius: 28,
        fontSize: 23,
        fontWeight: 700,
        ...style,
      }}
    >
      {children}
    </div>
  )
}
function Pointer({ x, y, p = 1 }) {
  return (
    <svg
      style={{
        ...at(x - 28, y - 28),
        width: 75,
        height: 75,
        opacity: p,
        overflow: 'visible',
      }}
    >
      <circle
        cx="28"
        cy="28"
        r={26 + 16 * (1 - p)}
        stroke="#f76c30"
        strokeWidth="4"
        fill="#fb87411c"
      />
      <path
        d="M29 27l11 34 6-12 15-5Z"
        fill={ink}
        stroke="white"
        strokeWidth="3"
      />
    </svg>
  )
}
function Phone({ id, f, turn }) {
  const review = id === 'camera',
    screen = review
      ? 'review'
      : id === 'tools'
        ? 'tools'
        : id === 'auto'
          ? 'settings'
          : 'home'
  const text = {
    convert: '5 miles to km',
    timer: 'Timer for 5 minutes',
    voice: 'Listening on device',
    camera: 'Open Camera',
    tools: 'Phone tools',
    auto: 'Auto · recommended',
  }[id]
  const reply = {
    convert: '≈ 8.05 km',
    timer: 'Set a 5-minute timer in Clock?',
    camera: 'Confirm or cancel',
    tools: 'Practice list',
    auto: 'Local commands first',
  }[id]
  const p = ease(f, turn - 3)
  const tilt = 2 * Math.sin(f / 46)
  return (
    <div style={{ ...at(0, 0), width: 580, height: 520 }}>
      <div
        style={{
          ...at(64, 0),
          ...card,
          overflow: 'hidden',
          width: 254,
          height: 496,
          borderRadius: 36,
          border: '7px solid #132946',
          transform: 'rotate(' + tilt + 'deg)',
        }}
      >
        <Img
          src={staticFile('android/' + screen + '.png')}
          style={{ width: '100%', display: 'block' }}
        />
      </div>
      <div style={{ ...at(247, 138), width: 315, ...fly(f, 10, 36) }}>
        <div
          style={{
            ...card,
            background: ink,
            color: 'white',
            padding: '20px 22px',
            fontSize: 24,
          }}
        >
          <div
            style={{
              ...center,
              justifyContent: 'start',
              gap: 13,
              fontSize: 17,
              letterSpacing: 2,
              color: mint,
              fontWeight: 700,
            }}
          >
            <Logo size={34} />
            SKYGLIDE
          </div>
          <div style={{ marginTop: 14 }}>
            {text.slice(0, Math.ceil(text.length * ease(f, 12, 38)))}
          </div>
          {id === 'voice' && <Wave f={f} on={f < turn + 43} />}
        </div>
        <div
          style={{
            ...card,
            padding: '19px 22px',
            marginTop: 14,
            ...fly(f, turn - 3),
            fontSize: id === 'convert' ? 37 : 24,
            fontWeight: 700,
            color: blue,
          }}
        >
          {id === 'voice'
            ? f < turn + 43
              ? '“Stop”'
              : 'Microphone off'
            : reply}
          {(review || id === 'timer') && (
            <div style={{ ...center, gap: 16, marginTop: 12 }}>
              <Tag style={{ fontSize: 19 }}>Confirm</Tag>
              <b style={{ fontSize: 19 }}>Cancel</b>
            </div>
          )}
        </div>
      </div>
      {review && <Pointer x={324 + 134 * p} y={351} p={ease(f, turn + 7)} />}
    </div>
  )
}
function Desktop({ id, f, turn }) {
  const p = ease(f, turn, 30),
    q = ease(f, 12, 29)
  const snap = id === 'snap',
    inked = id === 'ink'
  const w = snap ? 480 - 227 * q : 496
  const x = snap ? 44 - 24 * q + 276 * p : 37
  return (
    <div
      style={{
        ...at(0, 40),
        width: 570,
        height: 414,
        ...card,
        background: '#102544',
        padding: 10,
      }}
    >
      <div
        style={{
          borderRadius: 18,
          overflow: 'hidden',
          ...at(10, 10),
          width: 550,
          height: 394,
        }}
      >
        <Img
          src={staticFile('skyscape.webp')}
          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
        />
        <div
          style={{
            ...at(x - 10, 32),
            ...card,
            width: w,
            height: 300,
            borderRadius: 14,
            overflow: 'hidden',
            background: '#ffffff',
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              padding: '15px 19px',
              background: '#eff4fc',
              fontSize: 18,
              fontWeight: 700,
            }}
          >
            Notes
            <div
              style={{
                marginLeft: 'auto',
                background: 'white',
                padding: '5px 20px',
                borderRadius: 9,
                color: '#506580',
              }}
            >
              Search
            </div>
          </div>
          <div style={{ padding: '25px 25px', fontSize: 24 }}>
            <b style={{ fontSize: snap ? 25 : 32, letterSpacing: -1 }}>
              Saturday lunch
            </b>
            {['Fresh pasta', 'Tomatoes & basil', 'Lemon tart'].map((v, i) => (
              <div
                key={i}
                style={{ marginTop: 13, color: '#486185', fontSize: 21 }}
              >
                {'○　' + v}
              </div>
            ))}
          </div>
          {inked && (
            <svg style={{ ...at(0, 0), width: '100%', height: '100%' }}>
              <path
                d="M251 181 C170 165 15 167 12 202 S254 230 263 203 Q266 182 182 175"
                pathLength="1"
                strokeDasharray="1"
                strokeDashoffset={1 - ease(f, 16, 37) + ease(f, turn + 6, 30)}
                stroke="#f27837"
                strokeWidth="5"
                strokeLinecap="round"
                fill="none"
              />
            </svg>
          )}
        </div>
        {id === 'find' && (
          <>
            <Pointer x={116 + 332 * q} y={263 - 198 * q} p={q} />
            <svg style={{ ...at(136, 235), width: 50, height: 50 }}>
              <path
                fill={ink}
                stroke="white"
                strokeWidth="2"
                d="M3 3L13 38L19 25L34 21Z"
              />
            </svg>
          </>
        )}
      </div>
      <div
        style={{
          ...at(64, 353),
          ...center,
          ...card,
          width: 442,
          padding: 17,
          fontSize: 23,
          gap: 14,
          background: ink,
          color: 'white',
          ...fly(f, 4),
        }}
      >
        <Logo size={35} />
        {snap
          ? p > 0.5
            ? '“The other side”'
            : '“Snap this window left”'
          : inked
            ? p > 0.5
              ? 'Clear marks'
              : 'Mark a detail'
            : '“Where’s Search?”'}
      </div>
    </div>
  )
}
const stacks = {
  input: ['Test microphone', 'Open Pictures', 'Snap right', 'Show grid'],
  plan: ['Review your plan', 'Open Notepad', 'Snap right', 'Drop last step'],
  local: [
    'On this PC',
    'Whisper Base  ·  Speech',
    'Qwen2.5  ·  Planning',
    'Ollama  /  LM Studio  ·  Chat',
  ],
  privacy: [
    'Privacy controls',
    'Microphone  ·  Off',
    'Cloud voice  ·  Optional',
    'Share a window  ·  Ask first',
  ],
}
function Panel({ id, f, turn }) {
  const [heading, ...lines] = stacks[id]
  const checking = id === 'input',
    plan = id === 'plan'
  return (
    <div
      style={{
        ...at(27, 44),
        ...card,
        width: 522,
        padding: 32,
        background: ink,
        color: 'white',
      }}
    >
      <div
        style={{
          ...center,
          justifyContent: 'start',
          fontSize: 33,
          fontWeight: 700,
          letterSpacing: -1,
          gap: 16,
          marginBottom: 21,
        }}
      >
        <Logo size={52} />
        {heading}
      </div>
      {lines.map((text, i) => {
        const done = checking && f > ((i + 1) * (turn + 29)) / 3
        const dropping = plan && i === 1 ? ease(f, turn + 42) : 0
        return (
          <div
            key={text}
            style={{
              ...fly(f, 8 + 5 * i),
              padding: '18px 0',
              borderTop: '1px solid #496080',
              fontSize: 24,
              display: 'flex',
              alignItems: 'center',
              gap: 16,
              color: done || (plan && i === 2) ? mint : paper,
              opacity: ease(f, 8 + 5 * i) * (1 - 0.65 * dropping),
              textDecoration: dropping > 0.5 ? 'line-through' : 'none',
            }}
          >
            <div
              style={{
                ...center,
                width: 34,
                height: 34,
                borderRadius: 18,
                fontSize: 18,
                fontWeight: 700,
                background: done ? mint : '#345276',
                color: done ? ink : 'white',
              }}
            >
              {done ? '✓' : i + 1}
            </div>
            {text}
          </div>
        )
      })}
      {checking ? (
        <Wave f={f} on={f < turn + 29} />
      ) : (
        <div style={{ ...center, marginTop: 14, ...fly(f, turn) }}>
          <Tag style={{ background: mint, color: ink }}>
            {plan
              ? 'Allow once'
              : id === 'local'
                ? 'Local models'
                : 'You choose what to share'}
          </Tag>
        </div>
      )}
    </div>
  )
}
function Emblem({ f, end }) {
  const p = ease(f, 0, 36)
  return (
    <div style={{ ...at(0, 0), width: 570, height: 500, ...center }}>
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          style={{
            ...at(285 - 145 - i * 43, 250 - 145 - i * 43),
            width: 290 + 86 * i,
            height: 290 + 86 * i,
            borderRadius: '50%',
            border: '2px solid #ffffffaa',
            background: '#ffffff20',
            transform: 'scale(' + (p + 0.03 * Math.sin(i + f / 20)) + ')',
          }}
        />
      ))}
      <Logo
        size={222}
        style={{
          transform:
            'translate(' +
            (p - 1) * 500 +
            'px,' +
            (10 * Math.sin(f / 22) + 130 * (1 - p)) +
            'px) rotate(' +
            (-25 + 37 * p + Math.sin(f / 24) * 4) +
            'deg)',
          filter: 'drop-shadow(0 28px 23px #1835784a)',
        }}
      />
      <Tag
        style={{
          ...at(73, 405),
          background: ink,
          width: 424,
          fontSize: 26,
          ...fly(f, 24),
        }}
      >
        {end ? 'skyglide.pages.dev' : 'Android   +   Windows'}
      </Tag>
    </div>
  )
}
function Setup({ id, f, turn }) {
  const swap = ease(f, turn - 7, 21)
  const account = id === 'account'
  const shortcut = id === 'shortcut'
  const screens = id === 'welcome' ? ['welcome', 'access'] : [id]
  return (
    <div style={{ ...at(0, 0), width: 580, height: 480 }}>
      {screens.map((name, i) => (
        <div key={name} style={{
          ...at(0, 0), ...center, width: '100%', height: '100%',
          opacity: i ? swap : screens.length === 1 ? 1 : 1 - swap,
          transform: 'translateX(' + (screens.length > 1 ? (i - swap) * 108 : 0) +
            'px) scale(' + (.95 + .05 * ease(f, 0, 46)) + ')'
        }}>
          <Img src={staticFile('windows/' + name + '.png')} style={{
            ...card, width: account ? 530 : 366, borderRadius: 15
          }} />
        </div>
      ))}
      {account && <Tag style={{ ...at(100, 423), width: 380, ...fly(f, turn) }}>Text only · Optional</Tag>}
      {shortcut && <div style={{ ...at(59, 344), ...center, width: 462, gap: 10 }}>
        {['Ctrl','Shift','Space'].map((key, i) => (
          <div key={key} style={{
            ...card, padding: '17px 24px', fontSize: 30, fontWeight: 700,
            borderRadius: 15, background: ink, color: paper, borderBottom: '6px solid #366eb8',
            ...fly(f, 13 + i * 6)
          }}>{key}</div>
        ))}
      </div>}
    </div>
  )
}

function Tour() {
  const f = useCurrentFrame(),
    { width, height, durationInFrames } = useVideoConfig(),
    tall = height > width
  const i = scenes.findIndex((s) => s.end > f),
    s = scenes[i],
    id = s.key,
    t = f - s.start,
    turn = s.cues[1].start - s.start
  const last = i === scenes.length - 1,
    book = i === 0 || last,
    phone = i > 0 && i < 7
  const caption = s.cues.find((c) => f >= c.start - 3 && f < c.end + 5)
  const section = book
    ? 'OPEN SOURCE'
    : phone
      ? 'ANDROID'
      : id === 'account' ? 'ANDROID + WINDOWS' : id === 'privacy'
        ? 'PRIVACY'
        : 'WINDOWS'
  const enter = ease(t, 0, 16),
    leave = last ? 0 : ease(14 - (s.end - f), 0, 14)
  return (
    <AbsoluteFill
      style={{
        background: paper,
        color: ink,
        fontFamily: 'DM',
        letterSpacing: -0.4,
        overflow: 'hidden',
      }}
    >
      <style>{`*{box-sizing:border-box}@font-face{font-family:DM;src:url(${staticFile('DMSans_400Regular.woff')})}@font-face{font-family:DM;font-weight:700;src:url(${staticFile('DMSans_700Bold.woff')})}@font-face{font-family:Air;src:url(${staticFile('Fraunces_400Regular_Italic.woff')})}`}</style>
      <Img
        src={staticFile('skyscape.webp')}
        style={{
          ...at(0, 0),
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          opacity: book ? 0.9 : 0.5,
          transform: 'scale(1.075) translateX(' + Math.sin(f / 300) * 2 + '%)',
        }}
      />
      <AbsoluteFill
        style={{
          background: tall
            ? 'linear-gradient(#fffcf6 1%,#fffcf6bb 25%,#f8faff15 70%,#e5edff88)'
            : 'linear-gradient(108deg,#fffcf6 4%,#fffcf6ea 34%,#fffcf625 76%)',
        }}
      />
      <div
        style={{
          ...at(tall ? 55 : 75, tall ? 78 : 50),
          ...center,
          gap: 13,
          fontSize: 30,
          fontWeight: 700,
          letterSpacing: -1.3,
        }}
      >
        <Logo />
        SkyGlide
      </div>
      <div
        style={{
          position: 'absolute',
          top: tall ? 90 : 61,
          right: tall ? 55 : 76,
          fontSize: 19,
          fontWeight: 700,
          letterSpacing: 2,
        }}
      >
        {String(i + 1).padStart(2, '0')}　/　{scenes.length}
      </div>
      <AbsoluteFill
        style={{
          opacity: enter * (1 - leave),
          transform: 'translateX(' + ((1 - enter) * 34 - leave * 35) + 'px)',
        }}
      >
        <div
          style={{
            ...at(tall ? 30 : 76, tall ? 193 : 200),
            width: tall ? 660 : 565,
            textAlign: tall ? 'center' : 'left',
          }}
        >
          <div
            style={{
              fontSize: 19,
              letterSpacing: 4,
              fontWeight: 700,
              color: blue,
              marginBottom: 22,
            }}
          >
            {section}
          </div>
          <div
            style={{
              fontSize: tall ? 74 : 78,
              fontWeight: 700,
              letterSpacing: -4,
              lineHeight: 1.04,
              ...fly(t, 0),
            }}
          >
            {s.a}
          </div>
          <div
            style={{
              fontFamily: 'Air',
              fontSize: tall ? 79 : 82,
              letterSpacing: -4,
              lineHeight: 1.12,
              color: blue,
              ...fly(t, 4),
            }}
          >
            {s.b}
          </div>
          {!tall && (
            <svg width="360" height="75" viewBox="0 0 360 75">
              <path
                d="M1 48C84 12 163 70 209 40C259 7 183 8 216 44S309 37 341 20"
                pathLength="1"
                stroke={blue}
                strokeWidth="2.4"
                strokeDasharray="1"
                strokeDashoffset={1 - ease(t, 9, 42)}
                fill="none"
              />
            </svg>
          )}
        </div>
        <div
          style={{
            ...at(tall ? 70 : 635, tall ? 476 : 110),
            width: 580,
            height: 520,
          }}
        >
          {book ? (
            <Emblem f={t} end={last} />
          ) : phone ? (
            <Phone id={id} f={t} turn={turn} />
          ) : ['account', 'welcome', 'shortcut'].includes(id) ? (
            <Setup id={id} f={t} turn={turn} />
          ) : stacks[id] ? (
            <Panel id={id} f={t} turn={turn} />
          ) : (
            <Desktop id={id} f={t} turn={turn} />
          )}
        </div>
      </AbsoluteFill>
      {caption && (
        <div
          style={{
            ...at(0, tall ? 1000 : 607),
            width: '100%',
            height: tall ? 145 : 90,
            ...center,
          }}
        >
          <div
            style={{
              background: '#0b1d3bf5',
              color: 'white',
              fontSize: tall ? 29 : 27,
              lineHeight: 1.28,
              padding: '13px 26px',
              textAlign: 'center',
              maxWidth: tall ? 606 : 1130,
              borderRadius: 18,
              textWrap: 'balance',
            }}
          >
            {caption.text}
          </div>
        </div>
      )}
      <div
        style={{
          ...at(0, height - 6),
          width: (width * (f + 1)) / durationInFrames,
          background: blue,
          height: 6,
        }}
      />
    </AbsoluteFill>
  )
}
const Root = () => (
  <>
    {[
      ['SkyGlide', 1280, 720],
      ['Vertical', 720, 1280],
    ].map(([id, width, height]) => (
      <Composition
        key={id}
        id={id}
        component={Tour}
        fps={24}
        durationInFrames={scenes.at(-1).end}
        width={width}
        height={height}
      />
    ))}
  </>
)
registerRoot(Root)
