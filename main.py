"""CF321 • Smart IT Help Desk. Python standard library only."""
from pathlib import Path
import sys
import re
import sqlite3
import xml.etree.ElementTree as ET
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "helpdesk.owl"
APP = "https://example.org/cf321/helpdesk#"
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
OWL = "{http://www.w3.org/2002/07/owl#}"
RDFS = "{http://www.w3.org/2000/01/rdf-schema#}"
ABOUT, RESOURCE = RDF+"about", RDF+"resource"
ET.register_namespace("", APP)
for prefix, uri in [("rdf", RDF), ("owl", OWL), ("rdfs", RDFS)]:
    ET.register_namespace(prefix, uri[1:-1])

def local(value):
    return value.rsplit("#", 1)[-1]

AUTO = "Detect from description"
EXAMPLES = {
    "UniversityLMS": """اسايمنت اسيمنت اساينمنت تسليم واجب واجبات تكليف تكليفات شيت محاضرة محاضرات كورسات كويز مودل
assignment assignments homework coursework submission submit upload lecture lectures quiz quizzes course courses moodle LMS deadline
مش عارف ارفع الملف|مش قادر اسلم الحل|المحاضرة مش ظاهرة|ارفع حل الشيت|submit my work|turn in my work|upload my answer|learning platform|منصة التعليم""",
    "CampusWiFi": """wifi wireless internet network اتصال شبكة انترنت نت وايفاي راوتر
واي فاي|النت بيفصل|مفيش نت|connection drops|no connection|wi fi""",
    "StudentPortal": """portal registration enrollment fees بوابة تسجيل مصاريف
student portal|بوابة الطالب|تسجيل المواد|جدول الامتحانات|exam timetable|exam schedule|tuition fees""",
    "LabComputers": """keyboard mouse printer monitor كيبورد ماوس طابعة شاشة
lab computer|lab computers|lab pc|جهاز المعمل|كمبيوتر المعمل|لاب المعمل"""
}

def tokens(text):
    text = re.sub(r"[\u064b-\u065f\u0640]", "", text.casefold())
    text = re.sub("[أإآ]", "ا", text).replace("ى","ي").replace("ة","ه")
    return [w[2:] if w.startswith("ال") and len(w)>3 else w for w in re.findall(r"[^\W_]+", text)]

def detect_terms(description):
    from difflib import SequenceMatcher
    words = tokens(description)
    phrase = " " + " ".join(words) + " "
    scores = {}
    for service, examples in EXAMPLES.items():
        lines = examples.splitlines()
        anchors = set(tokens(" ".join(lines[:-1])))
        matched = set(words) & anchors
        score = 2 * len(matched)
        for word in set(words) - matched:
            if len(word) >= 5 and any(SequenceMatcher(None, word, ref).ratio() >= .84
                                      for ref in anchors if len(ref) >= 5):
                score += 1
        score += 4 * sum(" " + " ".join(tokens(example)) + " " in phrase
                         for example in lines[-1].split("|"))
        scores[service] = score
    ranked = sorted(scores, key=scores.get, reverse=True)
    return ranked[0] if scores[ranked[0]] > scores[ranked[1]] else None

CASES = {
    "UniversityLMS": """trying to attempt my project
turn in the final project before midnight
where do I attach my report for the professor
my submission is stuck on pending
the professor posted a task but I cannot open it
the deadline passed while uploading my file
the lecture recording disappeared from my class
cannot attempt the online exam
where are my marks for this quiz
الدكتور طالب مننا نسلم البحث ومش عارف ابعته
بحاول ارفع المشروع قبل المعاد
فين مكان تسليم البروجكت
المحاضرة المسجلة مش بتفتح
رفعت الفايل للدكتور واختفى
الامتحان الاونلاين مش بيفتح""",
    "CampusWiFi": """phone connects but nothing loads on campus
everyone in the library keeps getting disconnected
my laptop cannot get online
signal keeps dropping in the lecture hall
no internet connection
كل شوية يفصل ويرجع
الموبايل لاقط الشبكة بس مفيش انترنت
المواقع كلها مش بتفتح على شبكة الجامعة
الاشارة ضعيفة في المدرج""",
    "StudentPortal": """forgot my university account password
need to enroll in next semester classes
cannot pay my tuition fees
where is my exam timetable
cannot register my subjects
locked out of the student portal
نسيت الباسورد بتاع حساب الجامعة
عايز اسجل المواد للترم الجديد
مش لاقي جدول الامتحانات
بدفع المصاريف ومش راضي يقبل""",
    "LabComputers": """screen stays black on the lab computer
printer keeps jamming when I print
keys are stuck on the lab keyboard
the workstation will not power on
mouse pointer will not move
جهاز المعمل مش بيرضى يفتح
الشاشة سودا والكمبيوتر شغال
الطابعة مش بتطلع الورق
الماوس مش بيتحرك"""
}

# Short reports and paraphrases supplement the longer training examples.
SHORT = {
    "UniversityLMS": "project|exam|exams|quiz|homework|lecture|deadline|file too big|upload failed|submit button missing|attempt locked|my classes disappeared|video lecture missing|where is the task|project wont upload|مش عارف اسلم|مش لاقي الكورس|الامتحان قفل|الاسايمنت اختفى|المشروع مش بيترفع|الواجب مش ظاهر|الكويز قفل|المحاضره اختفت|عايز ارفع ملف|مش راضي يسلم|البروجكت|تسليم|امتحان|مشروع|اسايمنت",
    "CampusWiFi": "offline|wifi|wifi slow|keeps disconnecting|no signal|no connection|connected without internet|slow internet|weak signal|no wifi|pages wont load on campus|النت واقع|بطء النت|الشبكه واقعه|مفيش اشاره|بيفصل كل شويه|الواي فاي فصل|النت بطيء|مش لاقط شبكة|مش بيفتح اي موقع|نت|وايفاي",
    "StudentPortal": "forgot password|password|account locked|login failed|sign in failed|cant log in|fees|tuition|timetable|registration|add drop|enroll me|exam schedule|pay fees|student ID|نسيت الباسورد|نسيت كلمة السر|مش عارف ادخل حسابي|الحساب اتقفل|جدول الامتحانات|عايز اسجل ماده|تسجيل مواد|المصاريف|الباسورد|تسجيل الدخول|الجدول",
    "LabComputers": "frozen pc|black screen|pc wont start|no power|printer|mouse|keyboard|monitor|pc not working|cant print|screen flickers|lab device broken|الشاشه سودا|مش عارف اطبع|الطابعه عطلانه|الجهاز هنج|الكمبيوتر فصل|الكيبورد مش بيكتب|الماوس بايظ|المعمل|الطابعه"
}
for category, phrases in SHORT.items():
    CASES[category] += "\n" + phrases.replace("|", "\n")

def text_features(sentence):
    stop = set("need help please trying try cannot problem issue the a is in of to my i it but on do for في من مش انا على".split())
    features = set()
    for word in tokens(sentence):
        if word in stop or len(word) < 2:
            continue
        features.add("word:" + word)
        padded = "^" + word + "$"
        features.update(padded[i:i+3] for i in range(len(padded)-2))
    return features

from collections import Counter
from math import log, sqrt
SAMPLES = [(service, text_features(line)) for service, cases in CASES.items()
           for line in cases.splitlines()]
FREQUENCY = Counter(feature for _, features in SAMPLES for feature in features)
WEIGHT = {key: (1 + log((1 + len(SAMPLES))/(1 + count)))**2
          for key, count in FREQUENCY.items()}

def rank_examples(description):
    query = text_features(description)
    weights = lambda features: sum(WEIGHT.get(key, 6) for key in features)
    scores = {}
    for service, sample in SAMPLES:
        similarity = weights(query & sample) / sqrt(max(1, weights(query)*weights(sample)))
        scores[service] = max(scores.get(service, 0), similarity)
    return scores

def detect_service(description):
    words = set(tokens(description))
    generic = set(tokens("not working broken no works work doesnt it is help me please problem issue my need do you can fix this still cant open error مش شغال شغاله مشكله عطلان بايظ افتح مساعده عايز عندي في مش راضي يفتح"))
    if not words - generic:
        return None
    # Explicit service names take precedence over incidental tasks.
    names = {"UniversityLMS":{"lms","moodle","مودل"},
             "CampusWiFi":{"wifi","wireless","وايفاي"},
             "StudentPortal":{"portal","بوابه"},
             "LabComputers":{"printer","keyboard","طابعه","كيبورد"}}
    explicit = [key for key, terms in names.items() if words & terms]
    if len(explicit) > 1:
        return None
    if explicit:
        return explicit[0]
    scores = rank_examples(description)
    first, second = sorted(scores, key=scores.get, reverse=True)[:2]
    if scores[first] >= .37 and scores[first] - scores[second] >= .09:
        return first
    direct = detect_terms(description)
    if direct:
        return direct
    if scores[first] >= .22 and scores[first] - scores[second] >= .09:
        return first
    return None

class Model:
    """Forward-chain the named binary property chains in the supplied RDF/XML."""
    def __init__(self):
        self.tree = ET.parse(MODEL)
        self.root = self.tree.getroot()
        self.facts, self.chains = set(), []
        self.services = []
        subclasses = {"Service"}
        for node in self.root.findall(OWL+"Class"):
            if any(local(p.get(RESOURCE,"")) == "Service" for p in node.findall(RDFS+"subClassOf")):
                subclasses.add(local(node.get(ABOUT)))
        for node in self.root:
            name = local(node.get(ABOUT, ""))
            types = {local(item.get(RESOURCE, "")) for item in node.findall(RDF+"type")}
            if node.tag.startswith("{"+APP+"}"):
                types.add(node.tag.split("}")[-1])
            if types & subclasses:
                self.services.append(name)
            chain = node.find(OWL+"propertyChainAxiom")
            if chain is not None:
                left, right = [local(term.attrib[ABOUT]) for term in chain]
                self.chains.append((left, right, name))
            for prop in node:
                if prop.tag.startswith("{"+APP+"}") and RESOURCE in prop.attrib:
                    self.facts.add((name, prop.tag.split("}")[-1], local(prop.attrib[RESOURCE])))

    def infer(self, service):
        facts = self.facts | {("CurrentTicket","affectsService",service)}
        while True:
            added = {(a,out,c) for left,right,out in self.chains
                     for a,p,b in facts if p == left
                     for x,q,c in facts if x == b and q == right}
            if added <= facts:
                break
            facts |= added
        return sorted(c for a,p,c in facts if a == "CurrentTicket" and p == "assignedTo")

    def export(self, path, service, description):
        ticket = ET.SubElement(self.root, "{"+APP+"}Ticket", {ABOUT:"#CurrentTicket"})
        ET.SubElement(ticket, "{"+APP+"}affectsService", {RESOURCE:"#"+service})
        ET.SubElement(ticket, "{"+APP+"}summary").text = description
        try:
            self.tree.write(path, encoding="utf-8", xml_declaration=True)
        finally:
            self.root.remove(ticket)

class Desk:
    def __init__(self, window):
        self.window = window
        window.title("Smart IT Help Desk | CF321")
        window.geometry("920x660")
        window.minsize(650, 550)
        self.db = sqlite3.connect(ROOT/"helpdesk.db")
        self.db.execute("CREATE TABLE IF NOT EXISTS corrections(phrase TEXT PRIMARY KEY, service TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, service TEXT, summary TEXT, team TEXT, status TEXT)")
        self.model = Model()
        self.selected = None
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=28)
        style.configure("Action.TButton", background="#53409a", foreground="white", padding=7)
        frame = ttk.Frame(window, padding=20)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame,text="IT Support Desk",font=("Segoe UI",24,"bold")).pack(anchor="w")
        ttk.Label(frame,text="Type a short issue for a live suggestion. Saving a manual choice teaches this wording locally.").pack(anchor="w",pady=(0,12))
        form = ttk.Frame(frame)
        form.pack(fill="x")
        form.columnconfigure(1,weight=1)
        self.service = ttk.Combobox(form,values=[AUTO]+self.model.services,state="readonly")
        self.service.current(0)
        self.summary = ttk.Entry(form)
        for i,(label,widget) in enumerate([("Issue summary",self.summary),("Service (optional)",self.service)]):
            ttk.Label(form,text=label).grid(row=i,column=0,sticky="w",padx=(0,10))
            widget.grid(row=i,column=1,sticky="ew",pady=4)
        actions = ttk.Frame(frame)
        actions.pack(fill="x",pady=8)
        for title,fn in [("Save & infer",self.save),("New ticket",self.clear),("Resolve",self.resolve),("Export OWL",self.export)]:
            ttk.Button(actions,text=title,command=fn,style="Action.TButton" if title=="Save & infer" else "TButton").pack(side="left",padx=(0,5))
        self.result = tk.StringVar(value="Describe the issue in English or Arabic.")
        ttk.Label(frame,textvariable=self.result,wraplength=600,foreground="#473378",font=("Segoe UI",11)).pack(anchor="w",pady=8)
        self.grid = ttk.Treeview(frame,columns=("ID","Service","Team","Status"),show="headings",selectmode="browse")
        for col,width in zip(self.grid["columns"],(50,200,180,120)):
            self.grid.heading(col,text=col)
            self.grid.column(col,width=width,minwidth=40)
        self.grid.pack(fill="both",expand=True)
        self.grid.bind("<<TreeviewSelect>>",self.pick)
        self.summary.bind("<KeyRelease>", self.preview)
        self.service.bind("<<ComboboxSelected>>", self.preview)
        self.refresh()

    def route(self):
        text = self.summary.get().strip()
        selected = self.service.get()
        key = " ".join(tokens(text))
        if selected != AUTO:
            return selected, "Manual choice"
        learned = self.db.execute("SELECT service FROM corrections WHERE phrase=?", (key,)).fetchone()
        if learned and learned[0] in self.model.services:
            return learned[0], "Saved correction"
        predicted = detect_service(text)
        if predicted not in self.model.services:
            return "NewService", "Unclear description"
        return predicted, "Text match"

    def preview(self, event=None):
        if not self.summary.get().strip():
            self.result.set("Describe the problem in a few words.")
            return
        service, source = self.route()
        teams = self.model.infer(service)
        if teams:
            self.result.set(f"{source}  |  Ticket affects {service}. {service} is supported by {', '.join(teams)}.")
        else:
            self.result.set("Needs review. Save now or choose the affected service.")

    def refresh(self):
        self.grid.delete(*self.grid.get_children())
        for row in self.db.execute("SELECT id,service,team,status FROM tickets ORDER BY id DESC"):
            self.grid.insert("", "end",iid=str(row[0]),values=row)
        if self.selected:
            self.grid.selection_set(str(self.selected))

    def clear(self):
        self.selected = None
        self.service.set(AUTO)
        self.grid.selection_remove(*self.grid.selection())
        self.summary.delete(0,"end")
        self.result.set("New ticket")

    def pick(self,event):
        items = self.grid.selection()
        if not items:
            return
        self.selected = int(items[0])
        service,summary,team = self.db.execute("SELECT service,summary,team FROM tickets WHERE id=?",(self.selected,)).fetchone()
        self.service.set(AUTO)
        self.summary.delete(0,"end")
        self.summary.insert(0,summary)
        self.result.set(f"#{self.selected}  |  Ticket affects {service}  |  Responsible team: {team}")

    def save(self):
        service,summary = self.service.get(),self.summary.get().strip()
        if not summary:
            return messagebox.showinfo("Issue summary","Describe the issue before saving.")
        try:
            self.model = Model()
        except (ET.ParseError, OSError, ValueError, KeyError) as exc:
            return messagebox.showerror("Cannot load helpdesk.owl",str(exc))
        service, source = self.route()
        teams = self.model.infer(service)
        team = ", ".join(teams) or "No inferred team"
        status = "Assigned" if teams else "Needs review"
        with self.db:
            if source == "Manual choice":
                key = " ".join(tokens(summary))
                if key:
                    self.db.execute("INSERT OR REPLACE INTO corrections VALUES (?,?)",(key,service))
            if self.selected:
                self.db.execute("UPDATE tickets SET service=?,summary=?,team=?,status=? WHERE id=?",(service,summary,team,status,self.selected))
            else:
                self.selected = self.db.execute("INSERT INTO tickets(service,summary,team,status) VALUES(?,?,?,?)",(service,summary,team,status)).lastrowid
        self.refresh()

    def resolve(self):
        if not self.selected:
            return messagebox.showinfo("Resolve","Select a saved ticket.")
        with self.db:
            self.db.execute("UPDATE tickets SET status='Resolved' WHERE id=?",(self.selected,))
        self.refresh()

    def export(self):
        if not self.selected:
            return messagebox.showinfo("Export","Save or select a ticket first.")
        path = filedialog.asksaveasfilename(defaultextension=".owl",initialfile=f"ticket_{self.selected}.owl")
        if path:
            if Path(path).resolve() == MODEL.resolve():
                return messagebox.showinfo("Export","Choose a separate snapshot filename.")
            service,summary = self.db.execute("SELECT service,summary FROM tickets WHERE id=?",(self.selected,)).fetchone()
            Model().export(path, service, summary)
            messagebox.showinfo("Export","Open the snapshot in Protégé and run HermiT.")

if __name__ == "__main__":
    if "--test" in sys.argv:
        model = Model()
        for service,expected in [("UniversityLMS",["E-LearningTeam"]),("CampusWiFi",["NetworkTeam"]),("StudentPortal",["AccountsTeam"]),("LabComputers",["HardwareTeam"]),("NewService",[])]:
            actual = model.infer(service)
            assert actual == expected,(service,actual,expected)
            print(service,"expected:",expected,"actual:",actual,"PASS")
    else:
        win = tk.Tk()
        Desk(win)
        win.mainloop()

