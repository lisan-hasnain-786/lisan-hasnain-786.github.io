#!/usr/bin/env python3
"""Builds the six pages from one shared template. Run: python3 build.py"""
import hashlib
import re
from html import escape
from pathlib import Path

LINKEDIN = "https://www.linkedin.com/in/lisan-hasnain-2b9667194/"
GITHUB = "https://github.com/lisan-hasnain-786"
SITE = "https://lisanhasnain.com/"
VIDEO_ID = "AwBMaqPS6eI"
PATENT_1 = "https://patents.google.com/patent/US11640769B2/en"
PATENT_2 = "https://patents.google.com/patent/US11915607B2/en"
# Web3Forms access key. It is designed to be public; messages go to the email it was created with.
# The contact form is left out of the site while this is empty.
FORM_KEY = "a4d5ace0-a539-498b-9c13-bc4df4f14e27"

PAGES = [  # file, nav label
    ("index.html", "Home"),
    ("experience.html", "Experience"),
    ("testing.html", "Accessibility testing"),
    ("education.html", "Education"),
    ("projects.html", "Projects"),
    ("speaking.html", "Speaking"),
]
LABEL = dict(PAGES)
# Not in the main navigation: speech sits under Speaking, the others are in the footer.
LABEL["speech.html"] = "Commencement speech"
LABEL["contact.html"] = "Contact"
LABEL["request.html"] = "Request a quick check"
LABEL["accessibility.html"] = "Accessibility statement"

# Uncontracted braille: raised dot numbers for each letter.
DOTS = dict(zip("abcdefghijklmnopqrstuvwxyz", (
    "1 12 14 145 15 124 1245 125 24 245 13 123 134 1345 135 1234 12345 "
    "1235 234 2345 136 1236 2456 1346 13456 1356").split()))


def braille(text):
    cells, x = [], 0
    for ch in text.lower():
        if ch == " ":
            x += 22
            continue
        for n in range(1, 7):
            cx = x + 4 + (10 if n > 3 else 0)
            cy = 4 + ((n - 1) % 3) * 10
            state = "up" if str(n) in DOTS[ch] else "down"
            r = 3.6 if state == "up" else 1.6
            cells.append(f'<circle class="{state}" cx="{cx}" cy="{cy}" r="{r}"/>')
        x += 26
    w = x - 8
    return (f'<svg class="braille" viewBox="0 0 {w} 28" width="{round(w * 1.25)}" '
            f'height="35" aria-hidden="true" focusable="false">{"".join(cells)}</svg>')


def braille_display():
    """Writes an original drawing of a refreshable braille display, with pins spelling 'braille'."""
    cells = []
    for i, ch in enumerate("braille"):
        x = 30 + i * 44
        cells.append(f'<rect x="{x - 8}" y="22" width="34" height="56" rx="6" fill="#0d1424"/>')
        for n in range(1, 7):
            cx, cy = x + (18 if n > 3 else 0), 34 + ((n - 1) % 3) * 16
            up = str(n) in DOTS[ch]
            cells.append(f'<circle cx="{cx}" cy="{cy}" r="{6 if up else 3}" fill="{"#ffc233" if up else "#3a4a70"}"/>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 342 100" width="342" height="100">'
           '<rect x="1" y="1" width="340" height="98" rx="14" fill="#14213d" stroke="#66728c" stroke-width="2"/>'
           + "".join(cells) + "</svg>\n")
    Path(__file__).with_name("images").joinpath("braille-display.svg").write_text(svg, encoding="utf-8")


def section(ident, heading, body, cls=""):
    attr = f' class="{cls}"' if cls else ""
    return (f'<section aria-labelledby="{ident}"{attr}>\n'
            f'<h2 id="{ident}">{heading}</h2>\n{body}\n</section>')


def timeline(items):
    out = ['<ol class="entries timeline">']
    for when, title, where, body in items:
        out.append(f'<li><p class="meta">{when}</p><div><h3>{title}</h3>'
                   f'<p class="meta">{where}</p>{body}</div></li>')
    out.append("</ol>")
    return "\n".join(out)


def ul(*items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def patents():
    return ('<ul class="entries">'
            f'<li><h3><a href="{PATENT_1}">US Patent 11,640,769 B2</a></h3><p>Granted May 2, 2023. Filed May 26, 2021.</p></li>'
            f'<li><h3><a href="{PATENT_2}">US Patent 11,915,607 B2</a></h3><p>A continuation of the first, granted February 27, 2024.</p></li>'
            '</ul>')


PATENT_INTRO = ("<p>I’m a named inventor, with Abenezer Ayana and Mahamud Hussein, on two US patents for a modular refreshable braille display system, "
                "assigned to BraillEazy, Inc. A refreshable braille display raises and lowers small pins so you can read text by touch. "
                "Ours drives the pins with small electromagnets, and was designed to be affordable and easy to service.</p>")


def contact():
    if not FORM_KEY:
        return ""
    return section("contact", "Send me a message", f'''<p id="sent" class="sent" tabindex="-1">Thank you. Your message was sent.</p>
<p>All fields are required.</p>
<form class="contact" action="https://api.web3forms.com/submit" method="post">
<input type="hidden" name="access_key" value="{FORM_KEY}">
<input type="hidden" name="subject" value="Message from your portfolio">
<input type="hidden" name="redirect" value="{SITE}contact.html#sent">
<input type="checkbox" name="botcheck" hidden>
<label for="name">Your name</label>
<input id="name" name="name" type="text" autocomplete="name" required>
<label for="email">Your email address</label>
<input id="email" name="email" type="email" autocomplete="email" required>
<label for="message">Message</label>
<textarea id="message" name="message" rows="6" required></textarea>
<button type="submit">Send message</button>
</form>
<p class="meta">Your message is delivered by Web3Forms, a form-to-email service.</p>''')


def request_form():
    if not FORM_KEY:
        return ""
    return section("request", "Tell me what you need tested", f'''<p id="sent" class="sent" tabindex="-1">Thank you. Your request was sent.</p>
<p>This gets you a high-level look at the main barriers. It is not a deep audit or a conformance report.</p>
<p>Fill in every field except the ones marked optional. Please don’t include passwords or private information.</p>
<form class="contact" action="https://api.web3forms.com/submit" method="post">
<input type="hidden" name="access_key" value="{FORM_KEY}">
<input type="hidden" name="subject" value="Quick accessibility check request">
<input type="hidden" name="redirect" value="{SITE}request.html#sent">
<input type="checkbox" name="botcheck" hidden>
<label for="name">Your name</label>
<input id="name" name="name" type="text" autocomplete="name" required>
<label for="email">Your email address</label>
<input id="email" name="email" type="email" autocomplete="email" required>
<label for="organization">Organization (optional)</label>
<input id="organization" name="organization" type="text" autocomplete="organization">
<fieldset>
<legend>What should I test?</legend>
<label class="choice"><input type="radio" name="product" value="Website" required aria-invalid="false"> Website</label>
<label class="choice"><input type="radio" name="product" value="Mobile app" required aria-invalid="false"> Mobile app</label>
<label class="choice"><input type="radio" name="product" value="Desktop app" required aria-invalid="false"> Desktop app</label>
<label class="choice"><input type="radio" name="product" value="More than one" required aria-invalid="false"> More than one</label>
</fieldset>
<label for="address">Web address or app name</label>
<input id="address" name="address" type="text" required>
<label for="message">Tell me more about what you need tested</label>
<textarea id="message" name="message" rows="6" required></textarea>
<label for="deadline">When do you need results? (optional)</label>
<input id="deadline" name="deadline" type="text">
<button type="submit">Send request</button>
</form>
<p class="meta">Your request is delivered by Web3Forms, a form-to-email service.</p>''')


def version(name):
    """A short content hash, so browsers fetch a changed file instead of a saved copy."""
    return hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()[:8]


def page(file, title, lede, braille_text, description, content, parents=()):
    def link(href, text):
        """A link that also says in words when it is the current page or section,
        because not every screen reader and browser speaks aria-current."""
        state, note = "", ""
        if href == file:
            state, note = ' aria-current="page"', ", current page"
        elif href in parents:
            state, note = ' aria-current="true"', ", current section"
        hidden = f'<span class="visually-hidden">{note}</span>' if note else ""
        return f'<a href="{href}"{state}>{text}{hidden}</a>'

    nav = "".join(f"<li>{link(f, n)}</li>" for f, n in PAGES)
    crumbs = []
    if file != "index.html":
        for f in ("index.html", *parents):
            crumbs.append(f'<li><a href="{f}">{LABEL[f]}</a></li>')
    crumbs.append(f"<li>{link(file, LABEL[file])}</li>")
    doc_title = f"{LABEL[file]} | Lisan Hasnain"
    intro = f'<h1>{title}</h1>\n<p class="lede">{lede}</p>'
    if file == "index.html":
        intro = (f'<div class="intro"><div>{intro}</div>'
                 '<img class="portrait" src="images/lisan-hasnain.jpg" width="178" height="178" '
                 'alt="Lisan Hasnain smiling, wearing glasses, a gray suit jacket, a light blue shirt and a striped tie."></div>')
    # Skip to the first heading in main. Skipping to <main> itself made TalkBack read it all at once.
    heading = re.search(r'<h2 id="([^"]+)"', content)
    start = heading.group(1) if heading else "main"
    url = SITE + ("" if file == "index.html" else file)
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{doc_title}</title>
<meta name="description" content="{escape(description)}">
<meta name="color-scheme" content="light dark">
<link rel="canonical" href="{url}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:wght@400;700;800&amp;display=swap">
<link rel="stylesheet" href="styles.css?v={version("styles.css")}">
<script src="theme.js?v={version("theme.js")}"></script>
</head>
<body>
<a class="skip" href="#{start}">Skip to main content</a>
<header class="site-header">
<div class="wrap">
<div class="themes" hidden>
<button type="button" class="theme-toggle" data-choice="light" aria-pressed="false">Light mode</button>
<button type="button" class="theme-toggle" data-choice="dark" aria-pressed="false">Dark mode</button>
</div>
<div class="topbar">
<nav class="site-nav" aria-label="Site"><ul>{nav}</ul></nav>
</div>
{braille(braille_text)}
{intro}
</div>
</header>
<nav class="breadcrumb" aria-label="breadcrumb"><div class="wrap"><span class="visually-hidden">Breadcrumb</span><ol>{"".join(crumbs)}</ol></div></nav>
<main id="main" class="wrap">
{content}
</main>
<footer class="site-footer">
<div class="wrap">
<nav aria-label="Contact and profiles">
<ul>
<li>{link("request.html", "Request a quick accessibility check")}</li>
<li>{link("contact.html", "Contact me")}</li>
<li>{link("accessibility.html", "Accessibility statement")}</li>
<li><a href="{LINKEDIN}">Lisan Hasnain on LinkedIn</a></li>
<li><a href="{GITHUB}">Lisan Hasnain on GitHub</a></li>
</ul>
</nav>
<p>The dots at the top of each page spell its name in braille. Found an accessibility problem here? Please <a href="contact.html">tell me about it</a>.</p>
</div>
</footer>
</body>
</html>
'''
    Path(__file__).with_name(file).write_text(html, encoding="utf-8")


# ---------- Home ----------
braille_display()
page("index.html", "Lisan Hasnain",
     "Welcome! I’m glad you are here. I’m a digital accessibility specialist. I test websites and apps with assistive technology, such as screen readers, and help teams fix what blocks people.",
     "lisan hasnain",
     "Portfolio of Lisan Hasnain, a CPACC-certified digital accessibility specialist at Siteimprove.",
     "\n".join([
         section("patent", "Patented: a modular braille display",
                 '<img class="illustration" src="images/braille-display.svg" width="342" height="100" '
                 'alt="Drawing of a braille display: seven cells with raised pins that spell the word braille.">'
                 + PATENT_INTRO + patents()),
         section("now", "What I do now",
                 "<p>I’m a Digital Accessibility Specialist at Siteimprove, where I’ve worked since September 2024. I audit customer websites against WCAG, Section 508 and the ADA, combining manual testing with assistive technology with automated testing and remediation advice. That work has included customers in education, healthcare and local government.</p>"
                 '<p>I hold the Certified Professional in Accessibility Core Competencies (CPACC) credential from the International Association of Accessibility Professionals. <a href="experience.html">Read my full work history</a>.</p>'),
         section("at", "Assistive technology I test with",
                 "<p>I’m primarily a screen reader user, on Mac, Windows and iOS. I also test with other kinds of assistive technology and ways of using a device:</p>"
                 '<div class="prose"><ul>'
                 "<li>Screen readers</li>"
                 "<li>Keyboard only</li>"
                 "<li>Screen magnification and zoom</li>"
                 "<li>Voice control</li>"
                 "<li>Switch access</li>"
                 "<li>Braille displays</li>"
                 "</ul></div>"),
         section("how", "How I got here",
                 "<p>I’m visually impaired, a braille reader, and a long-time user of screen readers. As a student at the University of St. Thomas I found accessibility gaps in the university’s apps and websites, and worked with the web teams to fix them.</p>"
                 '<p>In May 2024 I was the student speaker at my business college’s commencement. <a href="speech.html">Watch the speech or read the transcript</a>.</p>'),
         section("more", "Look around",
                 '<ul class="entries">'
                 '<li><h3><a href="experience.html">Experience</a></h3><p>Siteimprove, U.S. Bank, Olin College, the University of St. Thomas and earlier roles.</p></li>'
                 '<li><h3><a href="education.html">Education</a></h3><p>Degrees, certifications, scholarships and student leadership.</p></li>'
                 '<li><h3><a href="projects.html">Projects</a></h3><p>What I’m building now, including an iPhone mirror for VoiceOver users, plus released Mac, Windows, Android and browser tools.</p></li>'
                 '<li><h3><a href="speaking.html">Speaking</a></h3><p>Conference sessions on CAPTCHAs and on fixing WCAG failures first.</p></li>'
                 '</ul>'),
     ]))

# ---------- Experience ----------
page("experience.html", "Experience",
     "Accessibility testing, software development and research, from a braille library to customer audits.",
     "experience",
     "Lisan Hasnain's work history in digital accessibility and software development.",
     "\n".join([
         section("pro", "Accessibility and software roles", timeline([
             ("September 2024 to present", "Digital Accessibility Specialist", "Siteimprove",
              ul("Audit customer websites for WCAG, Section 508 and ADA issues.",
                 "Test by hand with screen readers, alongside automated testing.",
                 "Work with clients to prioritise and resolve accessibility barriers.")),
             ("June to August 2023", "Student Research Intern", "Franklin W. Olin College of Engineering, Boston",
              "<p>Developed the tutorial feature for Clew Maps, an indoor navigation app. I had joined the Clew co-design program as a tester the summer before.</p>"),
             ("June to August 2022", "Software Development Intern", "U.S. Bank, Technology and Operations Services",
              ul("Ran production evaluation testing to support fraud detection.",
                 "Monitored the system so that code and applications flagged potential fraud correctly, and troubleshot testing issues.")),
             ("June to August 2021", "Software Development Intern", "U.S. Bank, Technology and Operations Services",
              ul("Implemented APIs to support a larger collections feature.",
                 "Built, deployed and ran my own API, and tested APIs with the Karate framework.")),
             ("January 2020 to May 2021", "UX Design Digital Accessibility Consultant Intern", "U.S. Bank",
              ul("Gave accessibility feedback to agile teams working on the mobile app, website and other tools.",
                 "Co-built a SharePoint site that shared team successes during the pandemic.")),
         ])),
         section("ust", "At the University of St. Thomas", timeline([
             ("Started June 2022", "Student Researcher", "Playful Learning Lab",
              "<p>Researched accessible ways to teach coding to deafblind elementary students at Metro Deaf School.</p>"),
             ("March 2020 to August 2024", "Developer Intern", "Innovation and Technology Services",
              "<p>Tested the university mobile app, faculty Canvas sites and web applications, and gave developers accessibility feedback.</p>"),
             ("September 2019 to March 2020", "Help Desk Student Worker", "Information Technology",
              "<p>Helped students with hardware and software by phone, email and in person, managed lab computers and helped build a campus hardware database.</p>"),
         ])),
         section("earlier", "Earlier roles", timeline([
             ("March 2018 to March 2019", "Student Worker, Aging Eyes Initiative", "Minnesota Department of Employment and Economic Development",
              ul("Provided tools to older people across the state who were experiencing low vision.",
                 "Managed the client database and worked with community partners to reach people.")),
             ("May to July 2018", "Leadership and Public Policy Analyst Intern", "Children for America",
              "<p>Learned how public policy works and how to write a policy proposal.</p>"),
             ("June 2016 to January 2017", "Student Worker, Braille Library", "Minnesota Department of Employment and Economic Development",
              "<p>Catalogued braille books to National Library Service standards and managed the database.</p>"),
         ])),
         section("skills", "Skills",
                 '<div class="prose">' + ul(
                     "<strong>Accessibility:</strong> WCAG, Section 508 and ADA auditing, manual and automated testing, remediation guidance",
                     "<strong>Assistive technology:</strong> VoiceOver, JAWS, braille",
                     "<strong>Development and testing:</strong> API development, Karate, front-end development, GitHub",
                     "<strong>Platforms:</strong> Mac and PC") + "</div>"),
     ]))

# ---------- Education ----------
page("education.html", "Education",
     "Two degrees from the University of St. Thomas, plus certifications and a lot of student leadership.",
     "education",
     "Lisan Hasnain's degrees, certifications, awards and student leadership.",
     "\n".join([
         section("degrees", "Degrees", timeline([
             ("2024", "Bachelor of Arts in Business Administration", "Opus College of Business, University of St. Thomas",
              "<p>Concentration in entrepreneurship, with minors in computer science and communication. Dean’s List.</p>"),
             ("May 2021", "Associate’s degree", "Dougherty Family College, University of St. Thomas",
              "<p>Dean’s List every semester.</p>"),
         ])),
         section("awards", "Scholarships and awards",
                 '<div class="prose">' + ul(
                     "DFC Excellence Scholarship, a competitive full-ride scholarship",
                     "Arlene Robinson Memorial Scholarship, for leadership in ITS",
                     "Gregory Marzolf Jr. Scholarship, for leadership and academics in disability services") + "</div>"),
         section("certs", "Certifications",
                 '<div class="prose">' + ul(
                     "Certified Professional in Accessibility Core Competencies (CPACC), IAAP, issued March 2024",
                     "Foundations of User Experience (UX) Design, Google through Coursera, January 2024",
                     "Test Accessibility Design with WAVE, Coursera, January 2024") + "</div>"),
         section("venture", "BraillEazy",
                 "<p>I was chief accessibility officer of BraillEazy, a student start-up designing a smartphone case for learning and using braille. In 2020 the team reached the top five at the Fowler Global Social Innovation Challenge, winning the Most Socially Innovative Award and an Audience Choice Award.</p>"
                 '<ul>'
                 '<li><a href="https://news.stthomas.edu/st-thomas-team-places-in-top-five-at-fowler-global-social-innovation-challenge-finals/">Read the St. Thomas news story about BraillEazy</a></li>'
                 '<li><a href="projects.html#patents">Read about the two US patents that came from our work</a></li>'
                 '</ul>'),
         section("lead", "Leadership and volunteering",
                 '<div class="prose">' + ul(
                     "National Society of Black Engineers: vice president, previously secretary",
                     "Accessibility for All: vice president",
                     "Data Science and Analytics Club: vice president",
                     "Society of Hispanic Professional Engineers: secretary",
                     "Muslim Student Association: board member",
                     "Tommy Tech: student advisor",
                     "Dougherty Family College: student advisory board",
                     "Google Accessibility Trusted Tester, trying pre-release products and services since 2019") + "</div>"),
     ]))


# ---------- Projects ----------
def project(name, repo, platform, summary):
    return (f'<li><h3>{name}</h3><p class="meta">{platform}</p><p>{summary}</p>'
            f'<p><a href="{GITHUB}/{repo}">{name} code on GitHub</a></p></li>')


def wip(name, platform, summary, repo=""):
    link = (f'<p><a href="{GITHUB}/{repo}">{name} code on GitHub</a></p>' if repo
            else '<p class="meta">The code is private while I work on it.</p>')
    return f'<li><h3>{name}</h3><p class="meta">{platform}</p><p>{summary}</p>{link}</li>'


page("projects.html", "Projects",
     "What I’m building now, the tools I’ve released and my braille display patents.",
     "projects",
     "Accessibility tools and apps by Lisan Hasnain, with source code on GitHub.",
     "\n".join([
         section("now", "Working on now", '<ul class="entries">' + "".join([
             wip("AccessibleMirror", "Mac and iPhone",
                 "Shows your iPhone in a Mac window and exposes its screen to Mac VoiceOver as real controls, so you can use the phone with VoiceOver commands and the keyboard."),
             wip("Accessible WhatsApp", "Mac",
                 "Hosts the official WhatsApp Web and adds an accessibility layer for VoiceOver."),
             wip("AccessibleTasks", "SwiftUI app",
                 "A task list designed around VoiceOver, with each task read as one item and actions available from the rotor."),
             wip("Text Expander", "Mac",
                 "Type a short abbreviation and it expands to the full phrase, with a VoiceOver-accessible window for managing shortcuts."),
             wip("Samsung Google-first setup", "Android",
                 "Scripts that make a Samsung phone Google-first and remove Samsung apps reversibly, without touching TalkBack."),
             wip("Quillhaven Health", "Website",
                 "An invented healthcare booking site that is deliberately inaccessible, for screen reader demos.", "quillhaven-health"),
         ]) + "</ul>"),
         section("patents", "Patents", PATENT_INTRO + patents()),
         section("describe", "Reading, writing and converting", '<ul class="entries">' + "".join([
             project("EazyDesc", "eazydesc", "Mac and Windows",
                     "Describes the picture or message your screen reader is on, using Claude, and answers follow-up questions."),
             project("Spellify", "spellify", "Mac and Windows",
                     "A spelling and grammar checker that appears only when you press its shortcut. Nothing watches your typing."),
             project("eazyConverter", "Eazyconverter", "Mac, iPhone and iPad",
                     "An accessible file converter and document reader. Open a PDF, Word file or web page, move through it by headings, and save it in another format."),
             project("copy++", "copy-plus-plus", "Mac",
                     "A clipboard history in the menu bar, built for VoiceOver and keyboard use first."),
         ]) + "</ul>"),
         section("control", "Email, messaging and home screens", '<ul class="entries">' + "".join([
             project("Oralis", "Oralis", "Mac",
                     "A voice-first assistant for handling Gmail and calendar without a mouse or reading the screen."),
             project("BetterAPP", "BetterAPP", "Mac",
                     "An unofficial, VoiceOver-first WhatsApp client. It is not affiliated with or endorsed by WhatsApp or Meta."),
             project("Tidepool Home Launcher", "tidepool-home-launcher", "Android",
                     "A calm, TalkBack-friendly home screen with no network access or data collection."),
         ]) + "</ul>"),
         section("testing", "Testing and screen reader tools", '<ul class="entries">' + "".join([
             project("WCAG Visual Audit", "wcag-visual-audit", "Chrome extension",
                     "Audits the visual WCAG 2.1 and 2.2 criteria on a page and writes a report that is comfortable to read with VoiceOver."),
             project("VoiceOver and JAWS Tools", "voiceover-jaws-tools", "Mac and Windows",
                     "An item chooser for VoiceOver and JAWS, plus a router that moves the Windows cursor to where JAWS is reading."),
         ]) + "</ul>"),
     ]))

# ---------- Speaking ----------
page("speaking.html", "Speaking",
     "Conference sessions for people who build and test the web.",
     "speaking",
     "Talks by Lisan Hasnain at John Slatin AccessU and the University of St. Thomas.",
     "\n".join([
         section("talks", "Conference sessions", timeline([
             ("May 12, 2026", "Don’t Sweat the Small Stuff: WCAG Failures First, Best Practices Later", "John Slatin AccessU 2026, Knowbility",
              "<p>A 90-minute advanced session on telling real WCAG failures apart from best practices, judging severity, and fixing what blocks people first.</p>"
              '<p><a href="https://knowbility.org/programs/john-slatin-accessu-2026/don-t-sweat-the-small-stuff-wcag-failures-first-best-practices-later">Session page for Don’t Sweat the Small Stuff</a></p>'),
             ("May 14, 2025", "Decoding the CAPTCHAs Puzzle: Barriers, Solutions, and Accessibility", "John Slatin AccessU 2025, Knowbility",
              "<p>How visual, audio and interactive CAPTCHAs shut people out, what WCAG says about it, and more accessible ways to authenticate.</p>"
              '<p><a href="https://knowbility.org/programs/john-slatin-accessu-2025/decoding-the-captchas-puzzle-barriers-solutions-and-accessibility">Session page for Decoding the CAPTCHAs Puzzle</a></p>'),
         ])),
         section("grad", "Commencement",
                 '<p>I spoke for my class at the Opus College of Business undergraduate commencement on May 25, 2024. <a href="speech.html">Watch “I saw nothing but beauty”</a>.</p>'),
         section("invite", "Invite me to speak",
                 f'<p>I talk about accessibility testing, prioritising fixes and what using a screen reader is really like. <a href="{LINKEDIN}">Message me on LinkedIn</a>.</p>'),
     ]))

# ---------- Commencement speech ----------
TRANSCRIPT = [
    ("Introduction of the speaker", [
        "<em>Announcer:</em> …business administration, entrepreneurship major with a minor in communications. He is currently pursuing opportunities in the digital accessibility space. Please help me welcome…",
        "<em>[Applause]</em>",
        "<em>Lisan:</em> Can you hold this for me?",
        "<em>[Music]</em>"]),
    ("Greeting", [
        "I’d like to begin in the name of God, the most compassionate, the most merciful.",
        "Dear fellow graduates, faculty, families, and friends, I’d like to greet you all with the Islamic greeting: assalamu alaykum, may peace be unto you all.",
        "My name is Lisan Hasnain. And in case you haven’t noticed yet, yes, I’m visually impaired. But while my eyes don’t work the same as yours, I’ve been blessed to see a lot over my last five years here as a student at St. Thomas.",
        "Standing here today, representing our class, is a bigger honor than I could have ever imagined. My journey here at the University of St. Thomas has been one of profound learning, not just academically, but in understanding the world from a unique perspective.",
        "Today, I hope to share five of the most important lessons I learned."]),
    ("Lesson one: each person has a superpower", [
        "Each person has a superpower. You just have to find it.",
        "St. Thomas brings together students from across the world. Many of whom come from far away, exotic places, places like Minnetonka, Blaine, Eden Prairie, and Plymouth.",
        "Obviously, I’m joking, but the truth is, we do have peers who have traveled quite a distance to be here. Students like Yubi Hassan. Yubi came to Minnesota after immigrating to America all the way from Somalia, and he saw an opportunity to bring the best of his African culture, premium tea, and use it to enrich the lives of people living here in America. So Yubi launched a business, Bluehorn Tea.",
        "Like Yubi, each of us has a unique set of experiences that result in a superpower, something we are put on this planet to do. Our job is to find that superpower, to cultivate it, and to share it with the world."]),
    ("Lesson two: ask questions", [
        "During my senior year capstone, we had an opportunity to help a nonprofit build their fundraising strategy. So we kicked off the project by meeting with the director. I remember being in that meeting, listening to this smart person talk about fundraising, about deliverables, about marketing and all that, and thinking to myself, “What in the world is she saying?”",
        "But thankfully, Sam Masek was there. And instead of listening silently, he had the courage to raise his hand and ask the question that the rest of us were all thinking.",
        "Sam teaches us a powerful lesson: smart people have the courage to ask questions."]),
    ("Lesson three: the T’s", [
        "The best way, and hear me out, the best way to lose all of your money is by buying food from T’s.",
        "I believe this lesson is self-explanatory. But seriously, when I started here, a burger and some fries was just $5.50. Now it’s like $10. Man, talk about inflation, am I right?"]),
    ("Lesson four: success is a team sport", [
        "Today is a profound moment for all of us. And by the way, can we take a moment to appreciate how amazing everyone looks today? Give a round of applause for yourselves out there.",
        "But the truth is, we are here today because other people helped us. During my first winter at St. Thomas, I remember going from OSS, the science building, to the Student Center. On the way, I got lost, and I heard a voice call out to me: “You’re about to hit a pothole.” A warm voice told me that I was in a construction zone, and he took my hand and guided me to where I needed to go.",
        "Often, the people who help us the most are not strangers. Rather, they are the people you can take for granted, people like our parents.",
        "I remember reading my St. Thomas acceptance letter all those years ago, and I was so happy. But soon thereafter, I was worried. How would I manage?",
        "My parents helped. My mother and father picked me up and dropped me off, five days per week, Monday to Friday, for five years, every single day, from Plymouth to St. Paul, even on snowy days, without ever complaining once. Mama, papa, can you please stand up? Can we give a round of applause for them?",
        "Also, I want to acknowledge my sister is here, Numa Zahara. Can you also stand up? And my cousin, all the way from DC, Ali. Can you please stand?",
        "<em>[Applause]</em>",
        "Sure, I may have needed more help than others, but take a moment to think: who were the people who helped you get to where you are today? Success is a team sport."]),
    ("Lesson five: walk in other people’s shoes", [
        "We need to walk in other people’s shoes to solve big problems.",
        "Where do the best business ideas come from? Chat, of course, right? I’m just kidding. But during our Entrepreneurship 250 class, Professor Alec Johnson taught us a valuable lesson: to solve problems and create outstanding solutions, it isn’t about working in a room like a mad scientist by yourself. Rather, the best solutions come by talking to people, by empathizing with them.",
        "Let me say that again. The best way to solve big problems is to talk to people who are different from you, and to put yourself into their shoes.",
        "Our world faces big challenges, and I often wonder: what is it like for that parent who struggles to put food on the table for their family? What is it like for the father who can’t afford to take his child to the urgent care? What is it like for that mom who lost her baby because of the war in Gaza?",
        "Listening to Professor Johnson made me wonder: how often do we honestly let ourselves walk in somebody else’s shoes? Because when we do, perhaps it’ll be a meaningful step towards solving many of our world’s greatest problems."]),
    ("Closing: I saw nothing but beauty", [
        "Class of 2024, thank you all, fellow graduates, faculty and administration, for being part of this incredible journey.",
        "We are graduating during a unique historical moment. A world that is warming. A country that is divided. An economy that is fragile. A T’s that is getting more and more expensive by the day.",
        "But seriously though, we get to decide how we see this world: half full or half empty. When I started at St. Thomas five years ago, I didn’t know what I would experience. But after witnessing countless stories like those of Yubi, Sam, and Professor Johnson, I saw nothing but beauty.",
        "I see nothing but beauty. I see nothing but beauty.",
        "Thank you all so much, and make sure you celebrate this moment.",
        "<em>[Applause]</em>",
        "<em>Announcer:</em> Thank you, Lisan, for that joyous and heartfelt message. We appreciate your inspiring words, and thank you for being our speaker today. It is now my honor to introduce…"]),
]
transcript = '<div class="transcript">\n' + "\n".join(
    f"<h3>{h}</h3>\n" + "\n".join(f"<p>{p}</p>" for p in ps) for h, ps in TRANSCRIPT) + "\n</div>"

page("speech.html", "I saw nothing but beauty",
     "My student commencement speech to the Class of 2024, Opus College of Business, University of St. Thomas.",
     "commencement speech",
     "Video and full transcript of Lisan Hasnain's 2024 University of St. Thomas commencement speech.",
     "\n".join([
         section("watch", "Watch the speech",
                 '<div class="video">'
                 f'<iframe src="https://www.youtube-nocookie.com/embed/{VIDEO_ID}?cc_load_policy=1&amp;rel=0" '
                 'title="Video: Lisan Hasnain’s commencement speech, I saw nothing but beauty, 10 minutes 33 seconds" '
                 'allow="encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe></div>'
                 '<p class="meta">10 minutes 33 seconds. Uploaded to YouTube by Amin Aaser. The video does not play until you start it. YouTube’s captions are automatic and contain mistakes, so use the transcript below for the exact words.</p>'
                 f'<p><a href="https://www.youtube.com/watch?v={VIDEO_ID}">Watch the commencement speech on YouTube</a></p>'),
         section("transcript", "Transcript",
                 "<p>The section headings were added to make the transcript easier to move through. They are not part of the speech.</p>" + transcript),
     ]),
     parents=("speaking.html",))

# ---------- Contact ----------
page("contact.html", "Contact me",
     "Questions about accessibility testing, speaking or my projects? Send me a message.",
     "contact",
     "Send a message to Lisan Hasnain.",
     contact())

# ---------- Accessibility testing ----------
page("testing.html", "Accessibility testing",
     "How I’ve tested websites and apps, first at the University of St. Thomas and now at Siteimprove.",
     "accessibility testing",
     "Lisan Hasnain's accessibility testing experience at Siteimprove and the University of St. Thomas.",
     "\n".join([
         section("siteimprove", "At Siteimprove",
                 '<p class="meta">Digital Accessibility Specialist, September 2024 to present</p><div class="prose">' + ul(
                     "Audit customer websites against WCAG, Section 508 and the ADA.",
                     "Test by hand with screen readers, alongside automated testing.",
                     "Explain findings to clients and help them prioritize and fix barriers.",
                     "Work with customers in education, healthcare and local government.") + "</div>"),
         section("university", "At the University of St. Thomas",
                 '<p class="meta">Developer Intern, Innovation and Technology Services, March 2020 to August 2024</p>'
                 "<p>I started out beta testing a university app and was then hired to test more of the university’s digital platforms.</p>"
                 '<div class="prose">' + ul(
                     "Tested the university mobile app for accessibility and gave developers feedback.",
                     "Reviewed Canvas sites created by faculty.",
                     "Tested web applications built into the university website.",
                     "Worked with web teams to fix the gaps I found.") + "</div>"),
         section("method", "How I rank what I find",
                 "<p>A long list of findings doesn’t help if people still can’t finish the task. I rank each one by what it does to the person using it.</p>"
                 '<div class="prose">' + ul(
                     "<strong>Blocker:</strong> someone can’t complete a key task with their assistive technology.",
                     "<strong>Barrier:</strong> they can, but only with real difficulty or a workaround.",
                     "<strong>Friction:</strong> the task works, but the experience is worse.",
                     "<strong>Polish:</strong> a best practice that doesn’t change whether the task can be done.") + "</div>"),
         section("ask", "Have something that needs testing?",
                 '<p>I offer a high-level check that points out the main barriers. It is not a deep audit. '
                 '<a href="request.html">Request a quick accessibility check</a>.</p>'),
     ]))

# ---------- Request testing ----------
page("request.html", "Request a quick accessibility check",
     "A high-level look at your website or app with a keyboard and screen reader, to spot the main barriers.",
     "quick check",
     "Ask Lisan Hasnain for a high-level accessibility check of a website or app.",
     request_form(),
     parents=("testing.html",))

# ---------- Accessibility statement ----------
# Say only what has really been tested. Update the date and lists after each round of testing.
def statement(ident, heading, body):
    return (f'<section aria-labelledby="{ident}">\n<h2 id="{ident}">{heading}</h2>\n'
            f'<div class="prose">{body}</div>\n</section>')


page("accessibility.html", "Accessibility statement",
     "Lisan Hasnain is committed to ensuring digital accessibility for people with disabilities. I am continually improving the experience for everyone and applying the relevant accessibility standards.",
     "accessibility",
     "Accessibility statement for lisanhasnain.com: conformance status, known issues, testing methods and feedback.",
     "\n".join([
         statement("efforts", "Efforts to support accessibility",
                   f'<p>This statement applies to <a href="{SITE}">lisanhasnain.com</a>. I take the following measures to ensure its accessibility:</p>'
                   "<ul><li>Accessibility is considered in the design and development of every page.</li>"
                   "<li>Pages use landmarks, headings in order, a skip link and breadcrumbs.</li>"
                   "<li>Keyboard focus is visible, and light and dark themes are offered.</li>"
                   "<li>Images have text alternatives and form fields have labels.</li></ul>"),
         statement("conformance", "Conformance status",
                   "<p>Current accessibility standard of the site: Web Content Accessibility Guidelines (WCAG) 2.2, level AA.</p>"
                   "<p>Current content conformance status: <strong>partially conformant</strong>. "
                   "Some parts of the content do not fully conform to the accessibility standard.</p>"),
         statement("issues", "Known accessibility issues",
                   "<p>Despite my best efforts, you may experience some issues. Please contact me if you find one that is not listed here.</p>"
                   "<ul><li><strong>Video captions:</strong> the commencement speech video has only automatic captions, which contain mistakes. "
                   'The <a href="speech.html">speech page has a full transcript</a>.</li>'
                   "<li><strong>Repeated announcements:</strong> some screen readers may say \u201ccurrent page\u201d or \u201cbreadcrumb\u201d twice.</li></ul>"),
         statement("compatibility", "Compatibility with browsers and assistive technology",
                   "<p>This site is designed to be compatible with the following browsers:</p>"
                   "<ul><li>Chrome</li><li>Safari</li><li>Firefox</li><li>Edge</li></ul>"
                   "<p>It is designed to be compatible with the following assistive technologies:</p>"
                   "<ul><li>Screen readers, including NVDA, JAWS, VoiceOver and TalkBack</li>"
                   "<li>Keyboard-only navigation</li>"
                   "<li>Screen magnification and zoom</li>"
                   "<li>Voice control</li></ul>"),
         statement("technologies", "Technologies",
                   "<p>The accessibility of this site relies on the following technologies:</p>"
                   "<ul><li>HTML</li><li>WAI-ARIA</li><li>CSS</li><li>JavaScript</li></ul>"),
         statement("assessment", "Assessment methods",
                   "<p>I assessed the accessibility of this site by self-evaluation, in December 2026:</p>"
                   "<ul><li>Text contrast measured on every page in both themes.</li>"
                   "<li>Keyboard testing with the Tab key in a Chromium-based browser.</li>"
                   "<li>TalkBack with Chrome on a simulated Android phone, on the accessibility testing and request pages.</li></ul>"
                   "<p>Testing with NVDA, JAWS, VoiceOver, Safari and Firefox is not complete.</p>"),
         statement("feedback", "Feedback process",
                   "<p>I welcome your feedback on the accessibility of this site. "
                   'Please <a href="contact.html">contact me through the contact form</a> and include the page, what you were doing, '
                   "and the browser and assistive technology you use.</p>"),
         statement("approval", "Formal approval of this accessibility statement",
                   "<p>This accessibility statement is approved by Lisan Hasnain, site owner.</p>"
                   "<p>It was created on 15 December 2026, following the format of the Siteimprove Accessibility Statement Generator.</p>"),
     ]))
