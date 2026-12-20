"""FUTAVIX 27 desktop lab. Run app.py; screenshots via --capture directory."""
import sys
from pathlib import Path
from PyQt5.QtWidgets import (QApplication,QMainWindow,QWidget,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,QGridLayout,QTableWidget,QTableWidgetItem,QHeaderView,QComboBox,QSlider,QFrame,QFileDialog,QMessageBox,QAbstractItemView,QSizePolicy)
from PyQt5.QtCore import Qt,QTimer
from PyQt5.QtGui import QPainter,QColor,QPen,QFont
from engine import Career,NAMES
NAV=['Overview','Squad','Tactics','Match centre','League','Transfers','Training','Finance','Career']
FILES=['overview','squad','tactics','match-centre','league','transfers','training','finance','career']
STYLE='''QWidget{background:#101923;color:#e8eff5;font-family:DejaVu Sans;font-size:13px}
QFrame#sidebar{background:#0b121b;border-right:1px solid #263746}
QFrame#panel{background:#162430;border:1px solid #2b3e4d;border-radius:8px}
QFrame#panel QLabel{background:transparent}
QLabel#brand{font-size:23px;font-weight:900;color:#39e3ac;letter-spacing:2px}
QLabel#heading{font-size:29px;font-weight:800}
QLabel#sub{color:#93a9ba;font-size:12px}
QLabel#big{font-size:34px;font-weight:800;color:#39e3ac}
QLabel#section{font-size:16px;font-weight:700}
QPushButton{background:#243747;color:#ebf4fb;padding:11px 15px;border:1px solid #385265;border-radius:5px;font-weight:600;text-align:left}
QPushButton:hover{background:#36566a} QPushButton#primary{background:#2bd3a0;color:#0b2322;border:0;font-weight:800;text-align:center}
QPushButton#nav{background:transparent;color:#9aafbe;border:0;padding:13px;text-align:left}
QPushButton#nav:checked{background:#1b3d39;color:#43edb7;border-left:3px solid #39e3ac}
QTableWidget{background:#15232f;alternate-background-color:#192a38;gridline-color:#263846;border:1px solid #2c4051;selection-background-color:#285e56}
QHeaderView::section{background:#233745;color:#b9d0dc;padding:10px;border:0;font-weight:700}
QTableWidget::item{padding:8px} QComboBox{padding:9px;background:#243747;border:1px solid #385265;border-radius:5px}
QSlider::groove:horizontal{height:6px;background:#273e4b;border-radius:3px}QSlider::handle:horizontal{width:18px;margin:-6px 0;background:#39e3ac;border-radius:9px}
'''
def label(s,style=None):
    w=QLabel(str(s)); w.setWordWrap(True);w.setSizePolicy(QSizePolicy.Preferred,QSizePolicy.Maximum)
    if style:w.setObjectName(style)
    return w
def btn(s,fn,primary=False):
    w=QPushButton(s);w.clicked.connect(fn)
    if primary:w.setObjectName('primary')
    return w
def panel(title=None):
    f=QFrame();f.setObjectName('panel');l=QVBoxLayout(f);l.setContentsMargins(20,17,20,17);l.setSpacing(12)
    if title:l.addWidget(label(title,'section'))
    return f,l
def table(headers,rows):
    t=QTableWidget(len(rows),len(headers));t.setHorizontalHeaderLabels(headers)
    t.setAlternatingRowColors(True);t.verticalHeader().hide();t.setEditTriggers(QAbstractItemView.NoEditTriggers);t.setSelectionBehavior(QAbstractItemView.SelectRows);t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch);
    for j,h in enumerate(headers):
        if h in ("Player","Club","Opponent","Transaction"):t.horizontalHeader().setSectionResizeMode(j,QHeaderView.ResizeToContents)
    t.verticalHeader().setDefaultSectionSize(35)
    for i,row in enumerate(rows):
        for j,v in enumerate(row):
            item=QTableWidgetItem(str(v));t.setItem(i,j,item)
    return t
def money(n):return f'€{n/1000000:,.2f}m'
class Pitch(QWidget):
    def __init__(self,s):super().__init__();self.s=s;self.setMinimumSize(400,420)
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
        rect=self.rect().adjusted(18,12,-18,-12);p.fillRect(rect,QColor('#1b674c'))
        x,y,w,h=rect.x(),rect.y(),rect.width(),rect.height()
        for i in range(0,8,2):p.fillRect(int(x+i*w/8),y,int(w/8),h,QColor('#216f53'))
        p.setPen(QPen(QColor('#9fc7ac'),2));p.drawRect(rect);p.drawLine(x,y+h//2,x+w,y+h//2);p.drawEllipse(x+w//2-45,y+h//2-45,90,90)
        p.drawRect(x+w//4,y,w//2,55);p.drawRect(x+w//4,y+h-55,w//2,55)
        formations={'4-3-3':[(.5,.92),(.15,.72),(.38,.72),(.62,.72),(.85,.72),(.5,.54),(.24,.4),(.76,.4),(.17,.15),(.5,.12),(.83,.15)],'4-4-2':[(.5,.92),(.15,.72),(.38,.72),(.62,.72),(.85,.72),(.15,.43),(.38,.43),(.62,.43),(.85,.43),(.35,.14),(.65,.14)],'4-2-3-1':[(.5,.92),(.15,.72),(.38,.72),(.62,.72),(.85,.72),(.35,.53),(.65,.53),(.15,.3),(.5,.3),(.85,.3),(.5,.12)]}
        for i,(xx,yy) in enumerate(formations[self.s.formation]):
            cx,cy=int(x+xx*w),int(y+yy*h);p.setBrush(QColor('#0d202c'));p.setPen(QPen(QColor('#53e9b5'),2));p.drawEllipse(cx-15,cy-15,30,30)
            p.setPen(QColor('#ffffff'));p.drawText(cx-15,cy-15,30,30,Qt.AlignCenter,str(i+1))
        p.end()
class Window(QMainWindow):
    def __init__(self,s=None):
        super().__init__();self.s=s or Career();self.resize(1360,850);self.setWindowTitle('FUTAVIX 27 | Management Lab')
        root=QWidget();self.setCentralWidget(root);outer=QHBoxLayout(root);outer.setContentsMargins(0,0,0,0);outer.setSpacing(0)
        side=QFrame();side.setObjectName('sidebar');side.setFixedWidth(226);self.side=QVBoxLayout(side);self.side.setContentsMargins(20,25,20,25);self.side.setSpacing(7)
        self.side.addWidget(label('FUTAVIX  27','brand'));self.side.addWidget(label('FOOTBALL MANAGEMENT LAB','sub'));self.side.addSpacing(26)
        self.buttons=[]
        for i,n in enumerate(NAV):
            b=btn(n,lambda _,i=i:self.show_page(i));b.setCheckable(True);b.setObjectName('nav');self.side.addWidget(b);self.buttons.append(b)
        self.side.addStretch();self.side.addWidget(label('NORTH HARBOUR FC','section'));self.side.addWidget(label('Fictional demo • Season 2026/27','sub'));outer.addWidget(side)
        body=QWidget();self.body=QVBoxLayout(body);self.body.setContentsMargins(28,23,28,23);self.body.setSpacing(15);outer.addWidget(body,1);self.show_page(0)
    def show_page(self,i):
        self.current=i
        for j,b in enumerate(self.buttons):b.setChecked(i==j)
        while self.body.count():
            item=self.body.takeAt(0)
            if item.widget():item.widget().deleteLater()
        head=QWidget();hl=QHBoxLayout(head);hl.setContentsMargins(0,0,0,0)
        titles=QVBoxLayout();titles.addWidget(label(NAV[i],'heading'));titles.addWidget(label(f'North Harbour FC    /    Demo League    /    Matchweek {min(self.s.week,14)} of 14','sub'));hl.addLayout(titles,1);hl.addWidget(btn('PLAY NEXT MATCH',lambda:self.play(),True));self.body.addWidget(head)
        page=QWidget();self.content=QVBoxLayout(page);self.content.setContentsMargins(0,0,0,0);self.content.setSpacing(13);self.body.addWidget(page,1)
        [self.overview,self.squad,self.tactics,self.match_centre,self.league,self.transfers,self.training,self.finance,self.career][i]()
    def add(self,w,stretch=0):self.content.addWidget(w,stretch)
    def stats(self,items):
        w=QWidget();l=QHBoxLayout(w);l.setContentsMargins(0,0,0,0);l.setSpacing(12)
        for title,value,sub in items:
            f,fl=panel();fl.addWidget(label(title,'sub'));fl.addWidget(label(value,'big'));fl.addWidget(label(sub,'sub'));l.addWidget(f,1)
        self.add(w)
    def gridpanels(self):
        w=QWidget();l=QHBoxLayout(w);l.setContentsMargins(0,0,0,0);l.setSpacing(13);self.add(w,1);return l
    def overview(self):
        s=self.s;self.stats([('CLUB BALANCE',money(s.budget),'Available funds'),('SQUAD FITNESS',f'{sum(p.fitness for p in s.players)//len(s.players)}%','Squad average'),('LEAGUE POINTS',s.standings['North Harbour FC'][6],f'{len(s.history)} matches played')])
        l=self.gridpanels();f,x=panel('Next fixture');x.addWidget(label('NORTH HARBOUR FC','section'));x.addWidget(label('VS','big'));x.addWidget(label(s.opponent,'section'));x.addWidget(label('Demo league · Original fictional club data','sub'));x.addWidget(btn('Prepare tactics',lambda:self.show_page(2),True));x.addStretch();l.addWidget(f,1)
        f,x=panel('Recent results');x.addWidget(table(['Week','Opponent','Score'],[(r['week'],r['opponent'],f"{r['home']} – {r['away']}") for r in s.history[-6:]]),1);l.addWidget(f,2)
    def squad(self):
        self.add(label('Starting XI: first 11 players. Select a reserve and promote into the lineup.','sub'))
        t=table(['Player','Position','Age','Attack','Defense','Fitness','Value'],[(p.name,p.position,p.age,p.attack,p.defense,f'{p.fitness}%',money(p.value)) for p in self.s.players]);self.add(t,1)
        def promote():
            i=t.currentRow()
            if i>=11:self.s.players[10],self.s.players[i]=self.s.players[i],self.s.players[10];self.show_page(1)
        self.add(btn('Promote selected reserve',promote,True))
    def tactics(self):
        s=self.s;l=self.gridpanels();f,x=panel('Formation board');pitch=Pitch(s);x.addWidget(pitch,1);l.addWidget(f,2)
        f,x=panel('Team instructions');x.addWidget(label('Formation','sub'));combo=QComboBox();combo.addItems(['4-3-3','4-4-2','4-2-3-1']);combo.setCurrentText(s.formation);combo.currentTextChanged.connect(lambda v:(setattr(s,'formation',v),pitch.update()));x.addWidget(combo)
        for title,key in [('Press intensity','press'),('Tempo','tempo')]:
            val=label(f'{title} · {getattr(s,key)}%','section');x.addWidget(val);slider=QSlider(Qt.Horizontal);slider.setRange(0,100);slider.setValue(getattr(s,key));slider.valueChanged.connect(lambda v,k=key,a=val,t=title:(setattr(s,k,v),a.setText(f'{t} · {v}%')));x.addWidget(slider)
        x.addStretch();x.addWidget(label('Changes feed the simplified probability model.','sub'));l.addWidget(f,1)
    def play(self):
        try:self.s.simulate();self.show_page(3)
        except ValueError as e:QMessageBox.information(self,'Career',str(e))
    def match_centre(self):
        if not self.s.history:self.add(label('Play a match to see a score, expected goals and goal events.','section'));return
        r=self.s.history[-1];self.stats([('NORTH HARBOUR FC',r['home'],f"xG {r['xgh']:.2f}"),('FULL TIME',f"{r['home']} – {r['away']}",f"Matchweek {r['week']}"),(r['opponent'].upper(),r['away'],f"xG {r['xga']:.2f}")])
        f,l=panel('Goal timeline');l.addWidget(table(['Minute','Team','Event'],[(f"{m}′",n,k) for m,n,k in r['events']] or [('—','—','No goals')]),1);self.add(f,1)
    def league(self):
        rows=sorted(self.s.standings.items(),key=lambda q:(q[1][-1],q[1][4]-q[1][5],q[1][4]),reverse=True)
        self.add(table(['#','Club','P','W','D','L','GF','GA','PTS'],[(i+1,n,*v) for i,(n,v) in enumerate(rows)]),1)
        self.add(label('Prototype standings: one round of simulated fixtures per matchweek; not a real league schedule.','sub'))
    def transfers(self):
        s=self.s;self.stats([('TRANSFER FUNDS',money(s.budget),'Available cash'),('SCOUTED PLAYERS',len(s.market),'Synthetic scouting pool')])
        t=table(['Player','Position','Age','Rating','Fee','Weekly wage'],[(p.name,p.position,p.age,p.rating,money(p.value),f'€{p.wage:,}') for p in s.market]);self.add(t,1)
        def buy():
            i=t.currentRow()
            if i<0:return
            try:s.buy(i);self.show_page(5)
            except ValueError as e:QMessageBox.information(self,'Transfer',str(e))
        self.add(btn('Sign selected player',buy,True))
    def training(self):
        s=self.s;self.stats([('FITNESS',f'{sum(p.fitness for p in s.players)//len(s.players)}%','Average'),('ATTACK',sum(p.attack for p in s.players)//len(s.players),'Average'),('DEFENSE',sum(p.defense for p in s.players)//len(s.players),'Average')])
        f,l=panel('Choose session');l.addWidget(label('Attack and defense increase one attribute but consume fitness; recovery restores fitness. No time limits in this sandbox.','sub'))
        for key in ['Attack','Defense','Recovery']:l.addWidget(btn(key,lambda _,k=key:(s.train(k),self.show_page(6)),key=='Recovery'))
        l.addStretch();self.add(f,1)
    def finance(self):
        s=self.s;self.stats([('CASH BALANCE',money(s.budget),'Current funds'),('WEEKLY PAYROLL',f'€{sum(p.wage for p in s.players):,}','All signed players')])
        f,l=panel('Ledger');l.addWidget(table(['Transaction','Amount'],[(n,f'{v:+,} EUR') for n,v in reversed(s.ledger)]),1);self.add(f,1)
    def career(self):
        f,l=panel('Local career');l.addWidget(label('Save your prototype career as a portable JSON file. Load an earlier save to continue.','sub'))
        def save():
            p,_=QFileDialog.getSaveFileName(self,'Save career','futavix-save.json','JSON (*.json)')
            if p:self.s.save(p)
        def load():
            p,_=QFileDialog.getOpenFileName(self,'Load career','','JSON (*.json)')
            if p:
                try:self.s=Career.load(p);self.show_page(8)
                except (OSError,ValueError,TypeError,KeyError) as e:QMessageBox.warning(self,'Invalid save',str(e))
        l.addWidget(btn('Save career',save,True));l.addWidget(btn('Load career',load));l.addStretch();self.add(f,1)
        self.add(label('Alpha lab • Fictional data • C# core remains separate • No licensed club logos or player images','sub'))
def main():
    app=QApplication(sys.argv);app.setStyle('Fusion');app.setStyleSheet(STYLE)
    s=Career();capture='--capture' in sys.argv
    if capture:
        for _ in range(3):s.simulate()
    window=Window(s);window.show()
    if capture:
        path=Path(sys.argv[sys.argv.index('--capture')+1]);path.mkdir(parents=True,exist_ok=True)
        app.processEvents()
        for i,name in enumerate(FILES):
            window.show_page(i);app.processEvents();window.grab().save(str(path/(name+'.png')))
        return 0
    return app.exec_()
if __name__=='__main__':sys.exit(main())
