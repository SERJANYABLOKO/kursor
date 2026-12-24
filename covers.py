# -*- coding: utf-8 -*-
"""Inline SVG-обложки курсов (без внешних картинок)."""

FONT_D = "Unbounded, Arial, sans-serif"
FONT_M = "'JetBrains Mono', Consolas, monospace"


def cover_svg(course):
    slug = course["slug"]
    label = f"Обложка курса {course['title']}"
    body = {
        "html": _html,
        "css": _css,
        "javascript": _js,
        "git-github": _git,
        "python": _python,
        "python-bots": _bots,
        "smm": _smm,
        "sql": _sql,
        "react": _react,
        "ai": _ai,
        "demo": _demo,
    }[slug](slug)
    return (
        f'<svg class="cover-svg" viewBox="0 0 400 230" role="img" aria-label="{label}" '
        f'xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice">{body}</svg>'
    )


def _demo(u):
    return f'''
    <defs>
      <pattern id="{u}-dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.5" fill="#0b0c0e" opacity=".18"/></pattern>
      <radialGradient id="{u}-glow" cx="70%" cy="30%" r="80%"><stop offset="0" stop-color="#ffffff" stop-opacity=".8"/><stop offset="1" stop-color="#ccff3f" stop-opacity="0"/></radialGradient>
    </defs>
    <rect width="400" height="230" fill="#ccff3f"/>
    <rect width="400" height="230" fill="url(#{u}-dots)"/>
    <circle cx="320" cy="70" r="120" fill="url(#{u}-glow)"/>
    <circle cx="42" cy="204" r="74" fill="#b7ee25"/>
    <text x="18" y="216" font-family="{FONT_D}" font-weight="900" font-size="96" fill="#0b0c0e" letter-spacing="-5">00</text>
    <g transform="rotate(-3 244 126)">
      <rect x="128" y="40" width="248" height="176" rx="18" fill="#0b0c0e" stroke="#0b0c0e" stroke-width="2.5"/>
      <circle cx="150" cy="60" r="4.5" fill="#ff7b54"/><circle cx="165" cy="60" r="4.5" fill="#ffd43b"/><circle cx="180" cy="60" r="4.5" fill="#ccff3f"/>
      <text x="198" y="64" font-family="{FONT_M}" font-size="10.5" fill="#fffdf8" opacity=".6">demo.html</text>
      <text x="150" y="96" font-family="{FONT_M}" font-size="13" fill="#ff7ab8">&lt;h1&gt;</text>
      <text x="164" y="118" font-family="{FONT_M}" font-weight="700" font-size="15" fill="#ccff3f">Привет, IT!</text>
      <text x="150" y="140" font-family="{FONT_M}" font-size="13" fill="#ff7ab8">&lt;/h1&gt;</text>
      <rect x="150" y="156" width="118" height="34" rx="17" fill="#ccff3f"/>
      <text x="166" y="178" font-family="{FONT_M}" font-weight="700" font-size="11.5" fill="#0b0c0e">&lt;button&gt;Старт&lt;/button&gt;</text>
    </g>
    <g transform="rotate(7 92 58)">
      <rect x="22" y="36" width="150" height="36" rx="18" fill="#0b0c0e"/>
      <text x="40" y="59" font-family="{FONT_M}" font-weight="700" font-size="12.5" fill="#ccff3f">БЕСПЛАТНО ВСЕМ</text>
    </g>
    '''


def _html(u):
    return f'''
    <defs><pattern id="{u}-dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.5" fill="#fff3df" opacity=".45"/></pattern></defs>
    <rect width="400" height="230" fill="#ff7b54"/>
    <rect width="150" height="230" fill="url(#{u}-dots)"/>
    <circle cx="44" cy="196" r="62" fill="#ffb38a" opacity=".55"/>
    <text x="16" y="220" font-family="{FONT_D}" font-weight="900" font-size="88" fill="#fff3df" letter-spacing="-4">&lt;/&gt;</text>
    <g transform="rotate(-4 270 125)">
      <rect x="162" y="42" width="220" height="170" rx="16" fill="#fff7ea" stroke="#0b0c0e" stroke-width="2.5"/>
      <line x1="162" y1="76" x2="382" y2="76" stroke="#0b0c0e" stroke-width="2.5"/>
      <circle cx="180" cy="59" r="4.5" fill="#ff6b4a"/><circle cx="195" cy="59" r="4.5" fill="#ffd43b"/><circle cx="210" cy="59" r="4.5" fill="#12b886"/>
      <rect x="180" y="92" width="82" height="15" rx="7.5" fill="#0b0c0e"/>
      <rect x="180" y="117" width="122" height="8" rx="4" fill="#0b0c0e" opacity=".28"/>
      <rect x="180" y="132" width="96" height="8" rx="4" fill="#0b0c0e" opacity=".28"/>
      <rect x="180" y="152" width="62" height="22" rx="11" fill="#ccff3f" stroke="#0b0c0e" stroke-width="2"/>
      <rect x="312" y="92" width="54" height="82" rx="10" fill="#ffd6c4" stroke="#0b0c0e" stroke-width="2"/>
      <path d="M322 150l12-16 10 10 8-8 8 14" fill="none" stroke="#0b0c0e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="328" cy="108" r="6" fill="#ff7b54"/>
    </g>
    '''


def _css(u):
    return f'''
    <rect width="400" height="230" fill="#4f63ff"/>
    <circle cx="352" cy="36" r="104" fill="#8c9bff" opacity=".65"/>
    <circle cx="42" cy="214" r="70" fill="#ccff3f"/>
    <text x="-4" y="206" font-family="{FONT_D}" font-weight="800" font-size="164" fill="#fffdf8">{'{'}</text>
    <text x="324" y="206" font-family="{FONT_D}" font-weight="800" font-size="164" fill="#fffdf8">{'}'}</text>
    <g transform="rotate(-8 226 128)"><rect x="152" y="82" width="150" height="92" rx="22" fill="#ccff3f" stroke="#0b0c0e" stroke-width="2.5"/></g>
    <g transform="rotate(5 214 118)">
      <rect x="138" y="60" width="154" height="116" rx="22" fill="#fffdf8" stroke="#0b0c0e" stroke-width="2.5"/>
      <circle cx="160" cy="84" r="10" fill="#ff5ca8"/>
      <rect x="180" y="76" width="66" height="14" rx="7" fill="#0b0c0e"/>
      <rect x="156" y="104" width="118" height="9" rx="4.5" fill="#0b0c0e" opacity=".22"/>
      <rect x="156" y="122" width="86" height="9" rx="4.5" fill="#0b0c0e" opacity=".22"/>
      <rect x="156" y="144" width="70" height="20" rx="10" fill="#4f63ff"/>
      <rect x="234" y="144" width="40" height="20" rx="10" fill="#ff7b54"/>
    </g>
    '''


def _js(u):
    return f'''
    <defs><pattern id="{u}-dots" width="15" height="15" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="#0b0c0e" opacity=".22"/></pattern></defs>
    <rect width="400" height="230" fill="#ffd43b"/>
    <rect width="180" height="230" fill="url(#{u}-dots)"/>
    <circle cx="76" cy="200" r="72" fill="#fff0a6"/>
    <text x="16" y="216" font-family="{FONT_D}" font-weight="900" font-size="114" fill="#0b0c0e" letter-spacing="-6">JS</text>
    <g transform="rotate(3 278 128)">
      <rect x="172" y="44" width="216" height="170" rx="16" fill="#14151a" stroke="#0b0c0e" stroke-width="2.5"/>
      <circle cx="192" cy="62" r="4.5" fill="#ff6b4a"/><circle cx="207" cy="62" r="4.5" fill="#ffd43b"/><circle cx="222" cy="62" r="4.5" fill="#12b886"/>
      <text x="188" y="98" font-family="{FONT_M}" font-size="13" fill="#fffdf8"><tspan fill="#ff7ab8">const</tspan> future =</text>
      <text x="200" y="118" font-family="{FONT_M}" font-size="13" fill="#ccff3f">() =&gt; "IT";</text>
      <text x="188" y="143" font-family="{FONT_M}" font-size="13" fill="#fffdf8"><tspan fill="#61dafb">while</tspan> (learn) {'{'}</text>
      <text x="200" y="163" font-family="{FONT_M}" font-size="13" fill="#fffdf8">build();</text>
      <text x="188" y="183" font-family="{FONT_M}" font-size="13" fill="#fffdf8">{'}'}</text>
      <rect x="188" y="191" width="9" height="4" fill="#ccff3f"/>
    </g>
    '''


def _git(u):
    return f'''
    <rect width="400" height="230" fill="#181322"/>
    <circle cx="322" cy="116" r="128" fill="#7c5cff" opacity=".28"/>
    <circle cx="52" cy="28" r="72" fill="#7c5cff" opacity=".2"/>
    <g fill="none" stroke-linecap="round">
      <path d="M88 34V208" stroke="#ccff3f" stroke-width="5"/>
      <path d="M88 112C142 112 148 68 196 68V148C148 148 142 172 88 172" stroke="#61dafb" stroke-width="5"/>
    </g>
    <g stroke="#181322" stroke-width="5">
      <circle cx="88" cy="58" r="10" fill="#ccff3f"/><circle cx="88" cy="112" r="10" fill="#ccff3f"/>
      <circle cx="88" cy="172" r="10" fill="#ccff3f"/><circle cx="88" cy="206" r="8" fill="#fffdf8"/>
      <circle cx="196" cy="68" r="9" fill="#61dafb"/><circle cx="196" cy="148" r="9" fill="#61dafb"/>
    </g>
    <rect x="22" y="148" width="76" height="24" rx="12" fill="#ccff3f"/>
    <text x="38" y="164" font-family="{FONT_M}" font-weight="700" font-size="12" fill="#0b0c0e">main</text>
    <rect x="210" y="42" width="100" height="24" rx="12" fill="#61dafb"/>
    <text x="224" y="58" font-family="{FONT_M}" font-weight="700" font-size="12" fill="#0b0c0e">feature</text>
    <g transform="rotate(4 310 166)">
      <rect x="236" y="128" width="140" height="78" rx="16" fill="#fffdf8" stroke="#0b0c0e" stroke-width="2.5"/>
      <circle cx="258" cy="151" r="9" fill="#7c5cff"/>
      <path d="M254 151l3 3 6-7" fill="none" stroke="#fffdf8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      <text x="274" y="155" font-family="{FONT_M}" font-weight="700" font-size="13" fill="#0b0c0e">git push</text>
      <text x="250" y="177" font-family="{FONT_M}" font-size="10.5" fill="#0b0c0e" opacity=".62">Everything up-to-date</text>
      <rect x="250" y="185" width="58" height="6" rx="3" fill="#12b886"/>
    </g>
    <g transform="rotate(-6 330 104)">
      <rect x="290" y="90" width="78" height="28" rx="14" fill="#ff6b4a"/>
      <text x="306" y="108" font-family="{FONT_M}" font-weight="700" font-size="12" fill="#0b0c0e">PR #10</text>
    </g>
    '''


def _python(u):
    return f'''
    <rect width="400" height="230" fill="#3776ab"/>
    <circle cx="65" cy="38" r="110" fill="#4f8cc9" opacity=".6"/>
    <circle cx="368" cy="212" r="90" fill="#2a5d8c"/>
    <rect x="278" y="96" width="96" height="96" rx="28" fill="#ffd43b" transform="rotate(18 326 144)"/>
    <rect x="300" y="118" width="96" height="96" rx="28" fill="#3776ab" transform="rotate(18 348 166)"/>
    <text x="18" y="204" font-family="{FONT_D}" font-weight="900" font-size="64" fill="#ffd43b">&gt;&gt;&gt;</text>
    <g transform="rotate(-3 238 124)">
      <rect x="96" y="46" width="286" height="164" rx="16" fill="#14151a" stroke="#0b0c0e" stroke-width="2.5"/>
      <circle cx="116" cy="65" r="4.5" fill="#ff6b4a"/><circle cx="131" cy="65" r="4.5" fill="#ffd43b"/><circle cx="146" cy="65" r="4.5" fill="#12b886"/>
      <text x="114" y="102" font-family="{FONT_M}" font-size="13" fill="#ffd43b">&gt;&gt;&gt; <tspan fill="#fffdf8">import future</tspan></text>
      <text x="114" y="128" font-family="{FONT_M}" font-size="13" fill="#ffd43b">&gt;&gt;&gt; <tspan fill="#fffdf8">future.learn(</tspan><tspan fill="#ccff3f">"Python"</tspan><tspan fill="#fffdf8">)</tspan></text>
      <text x="114" y="158" font-family="{FONT_M}" font-size="13" fill="#61dafb">Отличный старт!</text>
      <rect x="114" y="174" width="72" height="18" rx="9" fill="#3776ab"/>
      <text x="125" y="187" font-family="{FONT_M}" font-size="10.5" fill="#fffdf8">def level():</text>
    </g>
    '''


def _bots(u):
    return f'''
    <defs><pattern id="{u}-grid" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#0b0c0e" stroke-width="1" opacity=".12"/></pattern></defs>
    <rect width="400" height="230" fill="#12b886"/>
    <rect width="400" height="230" fill="url(#{u}-grid)"/>
    <circle cx="342" cy="34" r="92" fill="#4cd9ae" opacity=".65"/>
    <g transform="rotate(-3 136 156)">
      <rect x="24" y="118" width="218" height="78" rx="24" fill="#fffdf8" stroke="#0b0c0e" stroke-width="2.5"/>
      <path d="M46 194l-4 18 20-16z" fill="#fffdf8" stroke="#0b0c0e" stroke-width="2.5" stroke-linejoin="round"/>
      <text x="46" y="148" font-family="{FONT_M}" font-weight="700" font-size="14" fill="#0b0c0e">Привет! Я твой бот</text>
      <text x="46" y="172" font-family="{FONT_M}" font-size="12" fill="#0b0c0e" opacity=".65">Выбери направление 👇</text>
      <rect x="166" y="186" width="60" height="4" rx="2" fill="#12b886"/>
    </g>
    <g transform="rotate(2 296 92)">
      <rect x="214" y="62" width="162" height="60" rx="22" fill="#14151a" stroke="#0b0c0e" stroke-width="2.5"/>
      <text x="234" y="86" font-family="{FONT_M}" font-weight="700" font-size="14" fill="#ccff3f">/start</text>
      <text x="234" y="106" font-family="{FONT_M}" font-size="11.5" fill="#fffdf8">Помоги выбрать курс</text>
    </g>
    <g transform="rotate(-12 326 166)">
      <path d="M292 146l72-18-34 66-10-28z" fill="#ccff3f" stroke="#0b0c0e" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M320 166l24-24" stroke="#0b0c0e" stroke-width="2.5" stroke-linecap="round"/>
    </g>
    <rect x="26" y="82" width="76" height="24" rx="12" fill="#14151a"/>
    <circle cx="42" cy="94" r="4" fill="#ccff3f"/><text x="52" y="98" font-family="{FONT_M}" font-size="11" fill="#fffdf8">online</text>
    '''


def _smm(u):
    return f'''
    <rect width="400" height="230" fill="#ff5ca8"/>
    <circle cx="42" cy="204" r="94" fill="#ff8fc1" opacity=".7"/>
    <circle cx="364" cy="30" r="70" fill="#ffd43b" opacity=".85"/>
    <g stroke="#0b0c0e" stroke-width="3" stroke-linecap="round"><path d="M30 48h18M39 39v18"/><path d="M372 196h14M379 189v14"/></g>
    <g transform="rotate(-3 236 128)">
      <rect x="120" y="48" width="232" height="164" rx="20" fill="#fffdf8" stroke="#0b0c0e" stroke-width="2.5"/>
      <text x="140" y="78" font-family="{FONT_M}" font-weight="700" font-size="11" fill="#0b0c0e" opacity=".6">ОХВАТ ЗА НЕДЕЛЮ</text>
      <text x="140" y="108" font-family="{FONT_D}" font-weight="800" font-size="26" fill="#0b0c0e">+248%</text>
      <g>
        <rect x="142" y="154" width="24" height="40" rx="7" fill="#4f63ff"/>
        <rect x="178" y="138" width="24" height="56" rx="7" fill="#7c5cff"/>
        <rect x="214" y="124" width="24" height="70" rx="7" fill="#0b0c0e"/>
        <rect x="250" y="108" width="24" height="86" rx="7" fill="#ff7b54"/>
        <rect x="286" y="90" width="24" height="104" rx="7" fill="#ccff3f" stroke="#0b0c0e" stroke-width="2"/>
      </g>
      <path d="M144 140C190 132 228 114 300 74" fill="none" stroke="#0b0c0e" stroke-width="2.5" stroke-dasharray="5 5" stroke-linecap="round"/>
      <path d="M288 72l15.5 1-4.5 15" fill="none" stroke="#0b0c0e" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
    <g transform="rotate(5 106 132)">
      <rect x="28" y="106" width="152" height="54" rx="18" fill="#14151a" stroke="#0b0c0e" stroke-width="2.5"/>
      <circle cx="54" cy="133" r="14" fill="#ff5ca8"/>
      <path d="M54 139c-6-4-9-7-9-11a5 5 0 019-3 5 5 0 019 3c0 4-3 7-9 11z" fill="#fffdf8"/>
      <text x="76" y="130" font-family="{FONT_M}" font-weight="700" font-size="14" fill="#ccff3f">+1 248</text>
      <text x="76" y="147" font-family="{FONT_M}" font-size="10.5" fill="#fffdf8">подписчиков</text>
    </g>
    <g transform="rotate(7 318 184)">
      <rect x="272" y="170" width="98" height="28" rx="14" fill="#ccff3f" stroke="#0b0c0e" stroke-width="2"/>
      <text x="288" y="188" font-family="{FONT_M}" font-weight="700" font-size="11.5" fill="#0b0c0e">Reels · 12k</text>
    </g>
    '''


def _sql(u):
    return f'''
    <rect width="400" height="230" fill="#16b8d4"/>
    <circle cx="48" cy="202" r="84" fill="#ccff3f" opacity=".9"/>
    <circle cx="358" cy="40" r="76" fill="#7fe0f0" opacity=".55"/>
    <text x="14" y="214" font-family="{FONT_D}" font-weight="800" font-size="39" fill="#fffdf8">SELECT *</text>
    <g transform="rotate(2 230 130)">
      <rect x="102" y="44" width="258" height="172" rx="16" fill="#10161b" stroke="#0b0c0e" stroke-width="2.5"/>
      <rect x="102" y="44" width="258" height="34" rx="16" fill="#0b1116"/>
      <text x="122" y="66" font-family="{FONT_M}" font-weight="700" font-size="11.5" fill="#61dafb">id</text>
      <text x="172" y="66" font-family="{FONT_M}" font-weight="700" font-size="11.5" fill="#61dafb">course</text>
      <text x="292" y="66" font-family="{FONT_M}" font-weight="700" font-size="11.5" fill="#61dafb">price</text>
      <g font-family="{FONT_M}" font-size="12" fill="#fffdf8">
        <text x="122" y="104">01</text><text x="172" y="104">HTML</text><text x="292" y="104">149</text>
        <text x="122" y="134">02</text><text x="172" y="134">Python</text><text x="292" y="134">349</text>
        <text x="122" y="164">10</text><text x="172" y="164">AI</text><text x="292" y="164">749</text>
        <text x="122" y="194">∞</text><text x="172" y="194">в подписке</text>
      </g>
      <line x1="114" y1="114" x2="348" y2="114" stroke="#fffdf8" opacity=".12"/>
      <line x1="114" y1="144" x2="348" y2="144" stroke="#fffdf8" opacity=".12"/>
      <line x1="114" y1="174" x2="348" y2="174" stroke="#fffdf8" opacity=".12"/>
      <rect x="276" y="178" width="76" height="24" rx="7" fill="#ccff3f"/>
      <text x="288" y="194" font-family="{FONT_M}" font-weight="700" font-size="12" fill="#0b0c0e">0 ₽</text>
    </g>
    '''


def _react(u):
    return f'''
    <defs><pattern id="{u}-grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="#61dafb" stroke-width="1" opacity=".12"/></pattern></defs>
    <rect width="400" height="230" fill="#0f1722"/>
    <rect width="400" height="230" fill="url(#{u}-grid)"/>
    <circle cx="306" cy="118" r="112" fill="#61dafb" opacity=".1"/>
    <g transform="translate(306 118)" fill="none" stroke="#61dafb" stroke-width="4">
      <ellipse rx="76" ry="29"/>
      <ellipse rx="76" ry="29" transform="rotate(60)"/>
      <ellipse rx="76" ry="29" transform="rotate(120)"/>
      <circle r="13" fill="#61dafb" stroke="none"/>
    </g>
    <g transform="rotate(-2 138 126)">
      <rect x="26" y="56" width="212" height="150" rx="16" fill="#17202e" stroke="#61dafb" stroke-width="1.5" stroke-opacity=".55"/>
      <circle cx="46" cy="76" r="4.5" fill="#ff6b4a"/><circle cx="61" cy="76" r="4.5" fill="#ffd43b"/><circle cx="76" cy="76" r="4.5" fill="#12b886"/>
      <g font-family="{FONT_M}" font-size="12.5">
        <text x="44" y="108" fill="#ff7ab8">function <tspan fill="#61dafb">App</tspan><tspan fill="#fffdf8">() {'{'}</tspan></text>
        <text x="58" y="130" fill="#fffdf8">const [x, setX] =</text>
        <text x="58" y="152" fill="#ccff3f">  useState(0);</text>
        <text x="58" y="174" fill="#fffdf8">return &lt;Future /&gt;;</text>
        <text x="44" y="194" fill="#fffdf8">{'}'}</text>
      </g>
    </g>
    <rect x="268" y="182" width="108" height="26" rx="13" fill="#ccff3f"/>
    <text x="282" y="199" font-family="{FONT_M}" font-weight="700" font-size="11" fill="#0b0c0e">npm run build</text>
    '''


def _ai(u):
    return f'''
    <defs>
      <radialGradient id="{u}-orb" cx="35%" cy="30%" r="80%">
        <stop offset="0" stop-color="#fff7b0"/><stop offset=".35" stop-color="#ff7ab8"/>
        <stop offset=".7" stop-color="#7c5cff"/><stop offset="1" stop-color="#2f2ab8"/>
      </radialGradient>
      <pattern id="{u}-dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.6" fill="#0b0c0e" opacity=".2"/></pattern>
    </defs>
    <rect width="400" height="230" fill="#ccff3f"/>
    <rect width="150" height="230" fill="url(#{u}-dots)"/>
    <g fill="none" stroke="#0b0c0e" opacity=".28">
      <circle cx="282" cy="112" r="94" stroke-width="1.5" stroke-dasharray="4 7"/>
      <circle cx="282" cy="112" r="112" stroke-width="1.2"/>
    </g>
    <text x="12" y="216" font-family="{FONT_D}" font-weight="900" font-size="102" fill="#0b0c0e" letter-spacing="-5">AI</text>
    <circle cx="282" cy="112" r="64" fill="#0b0c0e"/>
    <circle cx="282" cy="112" r="56" fill="url(#{u}-orb)"/>
    <path d="M262 106c8-20 32-22 42-4" fill="none" stroke="#fffdf8" stroke-width="5" stroke-linecap="round" opacity=".65"/>
    <path d="M348 42l7 18 18 7-18 7-7 18-7-18-18-7 18-7z" fill="#0b0c0e"/>
    <path d="M54 48l5 12 12 5-12 5-5 12-5-12-12-5 12-5z" fill="#fffdf8"/>
    <g transform="rotate(-4 316 188)">
      <rect x="238" y="172" width="156" height="32" rx="16" fill="#14151a"/>
      <text x="254" y="193" font-family="{FONT_M}" font-weight="700" font-size="12" fill="#ccff3f">prompt → code</text>
    </g>
    '''
