"""FUTAVIX 27 desktop lab. Run app.py; screenshots via --capture directory."""
import sys, sqlite3, zipfile
from pathlib import Path
from PyQt5.QtWidgets import (QApplication,QMainWindow,QWidget,QLabel,QPushButton,QVBoxLayout,QHBoxLayout,QGridLayout,QTableWidget,QTableWidgetItem,QHeaderView,QComboBox,QSlider,QFrame,QFileDialog,QMessageBox,QInputDialog,QLineEdit,QSpinBox,QAbstractItemView,QSizePolicy)
from PyQt5.QtCore import Qt,QTimer
from PyQt5.QtGui import QPainter,QColor,QPen,QFont
from engine import Career,FORMATIONS,fixtures as make_fixtures
from storage import save_sqlite,load_career
from data_pack import load_pack,load_pack_directory,load_pack_archive,start_career,start_world_career,parse_pack,example_pack
NAV=['Overview','Squad','Tactics','Match centre','League','Transfers','Training','Finance','Career','Fixtures','Analytics','Data hub','Contracts','Medical','Rival clubs','Inbox']
FILES=['overview','squad','tactics','match-centre','league','transfers','training','finance','career','fixtures','analytics','data-hub','contracts','medical','rival-clubs','inbox']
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
QPushButton#nav{background:transparent;color:#9aafbe;border:0;padding:7px;text-align:left}
QPushButton#nav:checked{background:#1b3d39;color:#43edb7;border-left:3px solid #39e3ac}
QTableWidget{background:#15232f;alternate-background-color:#192a38;gridline-color:#263846;border:1px solid #2c4051;selection-background-color:#285e56}
QHeaderView::section{background:#233745;color:#b9d0dc;padding:10px;border:0;font-weight:700}
QTableWidget::item{padding:8px} QComboBox{padding:9px;background:#243747;border:1px solid #385265;border-radius:5px}
QLineEdit,QSpinBox{padding:8px;background:#243747;border:1px solid #385265;border-radius:5px}
QSlider::groove:horizontal{height:6px;background:#273e4b;border-radius:3px}QSlider::handle:horizontal{width:18px;margin:-6px 0;background:#39e3ac;border-radius:9px}
'''
def label(s,style=None):
    w=QLabel(str(s)); w.setTextFormat(Qt.PlainText); w.setWordWrap(True);w.setSizePolicy(QSizePolicy.Preferred,QSizePolicy.Maximum)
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
        if h in ("Player","Club","Opponent","Transaction","Home club","Away club"):t.horizontalHeader().setSectionResizeMode(j,QHeaderView.ResizeToContents)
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
            p.setPen(QColor("#e9ffed"));p.drawText(cx-57,cy+17,114,18,Qt.AlignCenter,self.s.players[i].name.split()[-1])
        p.end()
class XGChart(QWidget):
    def __init__(self,history):
        super().__init__();self.history=history;self.setMinimumHeight(190);self.setMaximumHeight(220)
    def paintEvent(self,e):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing);p.fillRect(self.rect(),QColor('#162430'))
        p.setPen(QColor('#dce8ef'));p.drawText(10,18,'Expected goals by match')
        p.setPen(QColor('#39e3ac'));p.drawText(self.width()-208,18,'■ xG for')
        p.setPen(QColor('#75a8df'));p.drawText(self.width()-106,18,'■ xG against')
        if not self.history:
            p.setPen(QColor('#93a9ba'));p.drawText(10,58,'Play a match to populate the chart.');p.end();return
        left,top=42,34;bottom=self.height()-25;right=self.width()-14
        scale=max(2.0,max(max(r['xgh'],r['xga']) for r in self.history))
        for tick in range(5):
            y=int(bottom-(bottom-top)*tick/4);p.setPen(QColor('#2b3e4d'));p.drawLine(left,y,right,y)
            p.setPen(QColor('#93a9ba'));p.drawText(2,y+5,f'{scale*tick/4:.1f}')
        n=len(self.history);step=(right-left)/n;bw=min(38,step*.27)
        for i,r in enumerate(self.history):
            center=left+(i+.5)*step
            for offset,value,color in [(-bw-2,r['xgh'],'#39e3ac'),(2,r['xga'],'#75a8df')]:
                h=int((bottom-top)*value/scale);p.fillRect(int(center+offset),bottom-h,int(bw),h,QColor(color))
            p.setPen(QColor('#93a9ba'));p.drawText(int(center-16),bottom+3,32,19,Qt.AlignCenter,str(r['week']))
        p.end()
class Window(QMainWindow):
    def __init__(self,s=None):
        super().__init__();self.s=s or Career();self.resize(1360,850);self.setWindowTitle('FUTAVIX 27 | Management Lab')
        root=QWidget();self.setCentralWidget(root);outer=QHBoxLayout(root);outer.setContentsMargins(0,0,0,0);outer.setSpacing(0)
        side=QFrame();side.setObjectName('sidebar');side.setFixedWidth(226);self.side=QVBoxLayout(side);self.side.setContentsMargins(20,25,20,25);self.side.setSpacing(4)
        self.side.addWidget(label('FUTAVIX  27','brand'));self.side.addWidget(label('FOOTBALL MANAGEMENT LAB','sub'));self.side.addSpacing(14)
        self.buttons=[]
        for i,n in enumerate(NAV):
            b=btn(n,lambda _,i=i:self.show_page(i));b.setCheckable(True);b.setObjectName('nav');self.side.addWidget(b);self.buttons.append(b)
        self.side.addStretch();self.club_label=label(self.s.club.upper(),'section');self.side.addWidget(self.club_label);self.season_label=label('Fictional demo','sub');self.side.addWidget(self.season_label);outer.addWidget(side)
        body=QWidget();self.body=QVBoxLayout(body);self.body.setContentsMargins(28,23,28,23);self.body.setSpacing(15);outer.addWidget(body,1);self.show_page(0)
    def show_page(self,i):
        self.current=i
        self.club_label.setText(self.s.club.upper());self.season_label.setText(f"{self.s.data_manifest.get('rights','fictional demo').title()} • Season {self.s.season_label}")
        for j,b in enumerate(self.buttons):b.setChecked(i==j)
        while self.body.count():
            item=self.body.takeAt(0)
            if item.widget():
                old=item.widget();old.setParent(None);old.deleteLater()
        head=QWidget();hl=QHBoxLayout(head);hl.setContentsMargins(0,0,0,0)
        titles=QVBoxLayout();titles.addWidget(label(NAV[i],'heading'));titles.addWidget(label(f'{self.s.club}  /  {self.s.league_name}  /  {self.s.season_label}  /  {"Season complete" if self.s.finished else f"Matchweek {self.s.week} of {len(self.s.schedule)}"}','sub'));hl.addLayout(titles,1);hl.addWidget(btn('START NEXT SEASON' if self.s.finished else 'PLAY NEXT MATCH',lambda:self.play(),True));self.body.addWidget(head)
        page=QWidget();self.content=QVBoxLayout(page);self.content.setContentsMargins(0,0,0,0);self.content.setSpacing(13);self.body.addWidget(page,1)
        [self.overview,self.squad,self.tactics,self.match_centre,self.league,self.transfers,self.training,self.finance,self.career,self.fixtures,self.analytics,self.data_hub,self.contracts,self.medical,self.rival_clubs,self.inbox][i]()
    def add(self,w,stretch=0):self.content.addWidget(w,stretch)
    def stats(self,items):
        w=QWidget();l=QHBoxLayout(w);l.setContentsMargins(0,0,0,0);l.setSpacing(12)
        for title,value,sub in items:
            f,fl=panel();fl.addWidget(label(title,'sub'));fl.addWidget(label(value,'big'));fl.addWidget(label(sub,'sub'));l.addWidget(f,1)
        self.add(w)
    def gridpanels(self):
        w=QWidget();l=QHBoxLayout(w);l.setContentsMargins(0,0,0,0);l.setSpacing(13);self.add(w,1);return l
    def overview(self):
        s=self.s;self.stats([('CLUB BALANCE',money(s.budget),'Available funds'),('SQUAD FITNESS',f'{sum(p.fitness for p in s.players)//len(s.players)}%','Squad average'),('LEAGUE POINTS',s.standings[s.club][6],f'{len(s.history)} matches played')])
        self.preview_panel()
        l=self.gridpanels();f,x=panel('Next fixture');x.addWidget(label(s.next_pair[0] if s.next_pair else 'Season complete','section'));x.addWidget(label('VS' if s.next_pair else 'FINAL','big'));x.addWidget(label(s.next_pair[1] if s.next_pair else s.ranking[0][0],'section'));x.addWidget(label(f'{"Home" if s.home else "Away"} fixture' if s.next_pair else 'League champion','sub'));x.addWidget(btn('Prepare tactics',lambda:self.show_page(2),True));x.addStretch();l.addWidget(f,1)
        f,x=panel('Recent results');x.addWidget(table(['Week','Opponent','Venue','Our score'],[(r['week'],r['opponent'],r.get('venue','Home'),f"{r['home']} – {r['away']}") for r in s.history[-6:]]),1);l.addWidget(f,2)
    def squad(self):
        self.add(label('Select any player and a starting slot to swap. Goalkeeper and outfield slots are validated.','sub'))
        roles=FORMATIONS[self.s.formation]
        t=table(['Slot','Player','Role','Age','Attack','Defense','Fitness','Status','Value'],[(roles[i] if i<11 else 'BENCH',p.name,p.position,p.age,p.attack,p.defense,f'{p.fitness}%',f'Out {p.injury_weeks}w' if p.injury_weeks else 'Fit',money(p.value)) for i,p in enumerate(self.s.players)])
        self.add(t,1)
        controls=QWidget();cl=QHBoxLayout(controls);cl.setContentsMargins(0,0,0,0)
        c=QComboBox();c.addItems([f'{i+1} • {r} — {self.s.players[i].name}' for i,r in enumerate(roles)]);cl.addWidget(c,1)
        def promote():
            i=t.currentRow()
            if i<0:return
            try:self.s.swap(i,c.currentIndex());self.show_page(1)
            except ValueError as e:QMessageBox.information(self,'Lineup',str(e))
        cl.addWidget(btn('Swap with selected slot',promote,True));cl.addWidget(btn('Refresh fit lineup',self.auto_lineup));self.add(controls)
    def auto_lineup(self):
        try:self.s.prepare_lineup();self.show_page(self.current)
        except ValueError as e:QMessageBox.warning(self,'Lineup',str(e))
    def tactics(self):
        s=self.s;l=self.gridpanels();f,x=panel('Formation board');pitch=Pitch(s);x.addWidget(pitch,1);l.addWidget(f,2)
        f,x=panel('Team instructions');x.addWidget(label('Formation','sub'));combo=QComboBox();combo.addItems(['4-3-3','4-4-2','4-2-3-1']);combo.setCurrentText(s.formation);combo.currentTextChanged.connect(lambda v:(setattr(s,'formation',v),pitch.update()));x.addWidget(combo)
        for title,key in [('Press intensity','press'),('Tempo','tempo')]:
            val=label(f'{title} · {getattr(s,key)}%','section');x.addWidget(val);slider=QSlider(Qt.Horizontal);slider.setRange(0,100);slider.setValue(getattr(s,key));slider.valueChanged.connect(lambda v,k=key,a=val,t=title:(setattr(s,k,v),a.setText(f'{t} · {v}%')));x.addWidget(slider);slider.sliderReleased.connect(self.show_tactics_preview)
        x.addStretch();x.addWidget(label('Changes feed the simplified probability model.','sub'));l.addWidget(f,1)
        combo.currentTextChanged.connect(lambda _:self.show_tactics_preview())
        self.preview_panel()
    def show_tactics_preview(self):
        self.show_page(2)
    def preview_panel(self):
        try:report=self.s.match_preview()
        except ValueError as error:
            self.add(label(str(error),'sub'));return
        if report is None:return
        f,l=panel(f"Match intelligence · {report['venue']} vs {report['opponent']}")
        l.addWidget(label(f"Projected xG  {report['xg_for']:.2f} – {report['xg_against']:.2f}   |   Starting XI fitness {report['fitness']}%",'section'))
        l.addWidget(label('  •  '.join(report['notes']),'sub'))
        self.add(f)
    def play(self):
        try:
            if self.s.finished:self.s.next_season();self.show_page(0)
            else:self.s.simulate();self.show_page(3)
        except ValueError as e:QMessageBox.information(self,'Career',str(e))
    def match_centre(self):
        if not self.s.history:self.add(label('Play a match to see a score, expected goals and goal events.','section'));return
        r=self.s.history[-1];self.stats([(self.s.club.upper(),r['home'],f"xG {r['xgh']:.2f}"),('FULL TIME',f"{r['home']} – {r['away']}",f"Matchweek {r['week']} · {r.get('venue','Home')}"),(r['opponent'].upper(),r['away'],f"xG {r['xga']:.2f}")])
        f,l=panel('Goal timeline');l.addWidget(table(['Minute','Team','Event'],[(f"{m}′",n,k) for m,n,k in r['events']] or [('—','—','No goals')]),1);self.add(f,1)
    def league(self):
        selector=QComboBox();selector.addItems([self.s.league_name,*self.s.other_leagues]);self.add(selector)
        listing=table(['#','Club','P','W','D','L','GF','GA','PTS'],[]);self.add(listing,1)
        def refresh():
            name=selector.currentText()
            rows=self.s.ranking if name==self.s.league_name else sorted(self.s.other_leagues[name]['standings'].items(),key=lambda q:(-q[1][-1],-(q[1][4]-q[1][5]),-q[1][4],q[0]))
            listing.setRowCount(len(rows))
            for i,(club,values) in enumerate(rows):
                for j,value in enumerate((i+1,club,*values)):listing.setItem(i,j,QTableWidgetItem(str(value)))
        selector.currentIndexChanged.connect(refresh);refresh()
        self.add(label('Double round robin · points, goal difference, goals scored. Legacy imports retain original fixtures.','sub'))
    def transfers(self):
        s=self.s;self.stats([('TRANSFER FUNDS',money(s.budget),'Available cash'),('FREE AGENTS',len(s.market),'Available market'),('RIVAL CLUBS',len(s.rivals),'Negotiable rosters')])
        selector=QComboBox();selector.addItem('Free-agent pool',None)
        for name in s.rivals:selector.addItem(name,name)
        for league,state in s.other_leagues.items():
            for club in state.get('rosters',{}):selector.addItem(f'{club} · {league}',f'{league}::{club}')
        self.add(selector)
        t=table(['Player','Position','Age','Rating','Asking fee','Weekly wage','Contract'],[]);self.add(t,1)
        f,l=panel('Transfer offer · EUR');controls=QWidget();cl=QHBoxLayout(controls);cl.setContentsMargins(0,0,0,0)
        fee=QLineEdit();wage=QLineEdit();years=QSpinBox();years.setRange(2,5);years.setValue(3)
        for title,input_ in [('Fee',fee),('Weekly wage',wage),('Seasons',years)]:
            column=QVBoxLayout();column.addWidget(label(title,'sub'));column.addWidget(input_);cl.addLayout(column,1)
        l.addWidget(controls)
        status=label('Select a target; the asking fee and wage are prefilled. Four weeks of wages must remain affordable.','sub');l.addWidget(status)
        def pool():
            seller=selector.currentData()
            if seller is None:return s.market
            if '::' in seller:
                league,club=seller.split('::',1)
                return s.external_roster(league,club)
            return s.rivals[seller]
        def select():
            i=t.currentRow()
            if 0<=i<len(pool()):
                p=pool()[i];fee.setText(str(p.value));wage.setText(str(p.wage))
            else:fee.clear();wage.clear()
        def refresh():
            t.setRowCount(len(pool()))
            for i,p in enumerate(pool()):
                for j,v in enumerate((p.name,p.position,p.age,p.rating,money(p.value),f'€{p.wage:,}',p.contract_years)):
                    t.setItem(i,j,QTableWidgetItem(str(v)))
            t.clearSelection()
            if pool():t.selectRow(0)
            select()
        def buy():
            i=t.currentRow()
            if i<0:return
            try:
                if s.transfer_offer(selector.currentData(),i,int(fee.text()),int(wage.text()),years.value()):self.show_page(5)
                else:status.setText('Offer rejected. Review the asking terms or squad availability.')
            except ValueError as e:status.setText(str(e))
        t.itemSelectionChanged.connect(select);selector.currentIndexChanged.connect(refresh);refresh()
        l.addWidget(btn('Sign selected player',buy,True));self.add(f)
    def training(self):
        s=self.s;self.stats([('FITNESS',f'{sum(p.fitness for p in s.players)//len(s.players)}%','Average'),('ATTACK',sum(p.attack for p in s.players)//len(s.players),'Average'),('DEFENSE',sum(p.defense for p in s.players)//len(s.players),'Average')])
        f,l=panel('Choose session');l.addWidget(label('Attack and defense improve an attribute but consume fitness; recovery restores fitness. Two sessions per matchweek.','sub'))
        l.addWidget(label(f'Sessions used: {s.sessions} / 2','section'))
        def train(key):
            try:s.train(key);self.show_page(6)
            except ValueError as e:QMessageBox.information(self,'Training',str(e))
        for key in ['Attack','Defense','Recovery']:
            b=btn(key,lambda _,k=key:train(k),key=='Recovery');b.setEnabled(s.sessions<2 and not s.finished);l.addWidget(b)
        l.addStretch();self.add(f,1)
    def finance(self):
        s=self.s;self.stats([('CASH BALANCE',money(s.budget),'Current funds'),('WEEKLY PAYROLL',f'€{sum(p.wage for p in s.players):,}','All signed players')])
        f,l=panel('Ledger');l.addWidget(table(['Transaction','Amount'],[(n,f'{v:+,} EUR') for n,v in reversed(s.ledger)]),1);self.add(f,1)
    def career(self):
        self.stats([('CURRENT SEASON',self.s.season_label,'Career year'),('COMPLETED SEASONS',len(self.s.archives),'Archive')])
        f,l=panel('Local career database');l.addWidget(label('Save a portable SQLite database. Earlier FUTAVIX JSON files can still be imported.','sub'))
        def save():
            p,_=QFileDialog.getSaveFileName(self,'Save career','futavix-save.sqlite','SQLite (*.sqlite)')
            if p:
                try:save_sqlite(self.s,p if p.endswith('.sqlite') else p+'.sqlite')
                except (OSError,ValueError,sqlite3.Error) as e:QMessageBox.warning(self,'Save failed',str(e))
        def load():
            p,_=QFileDialog.getOpenFileName(self,'Load career','','FUTAVIX save (*.sqlite *.db *.json)')
            if p:
                try:self.s=load_career(p);self.show_page(8)
                except (OSError,ValueError,TypeError,KeyError,sqlite3.Error) as e:QMessageBox.warning(self,'Invalid save',str(e))
        l.addWidget(btn('Save SQLite career',save,True));l.addWidget(btn('Load career or legacy JSON',load));self.add(f)
        f,l=panel('Season archive');rows=[]
        for a in self.s.archives:
            rank=sorted(a['standings'].items(),key=lambda q:(-q[1][-1],-(q[1][4]-q[1][5]),-q[1][4],q[0]))
            pos=next(i+1 for i,(n,_) in enumerate(rank) if n==self.s.club)
            rows.append((a['season'],rank[0][0],pos,a['standings'][self.s.club][-1]))
        l.addWidget(table(['Season','Champion','Our rank','Points'],rows),1);self.add(f,1)
        history=[]
        for archive in self.s.archives:
            for league,state in archive.get('other_leagues',{}).items():
                ranking=sorted(state['standings'].items(),key=lambda q:(-q[1][-1],-(q[1][4]-q[1][5]),-q[1][4],q[0]))
                if ranking:history.append((f"{archive['season']}/{str(archive['season']+1)[-2:]}",league,ranking[0][0],ranking[0][1][-1]))
        if history:
            f,l=panel('Other league champions')
            l.addWidget(table(['Season','League','Champion','Points'],history),1);self.add(f,1)
    def fixtures(self):
        s=self.s;self.add(label(f'{len(s.schedule)} rounds · {len(s.club_strengths)} clubs · every pairing has one home and one away fixture. Legacy saves retain the old schedule.','sub'))
        controls=QWidget();cl=QHBoxLayout(controls);cl.setContentsMargins(0,0,0,0)
        c=QComboBox();c.addItems(['Our matches','All league matches',*s.other_leagues]);cl.addWidget(c);cl.addStretch();self.add(controls)
        f,l=panel('Season schedule');self.add(f,1)
        def update():
            while l.count()>1:
                item=l.takeAt(1)
                if item.widget():
                    old=item.widget();old.setParent(None);old.deleteLater()
            background=s.other_leagues.get(c.currentText())
            rounds=make_fixtures(background['strengths']) if background else s.schedule
            lookup={(r['week'],r['home']):r for r in (background['results'] if background else s.results)}
            rows=[]
            for i,pairs in enumerate(rounds,1):
                for a,b in pairs:
                    if c.currentIndex()==0 and s.club not in (a,b):continue
                    r=lookup.get((i,a))
                    score=f"{r['home_goals']} – {r['away_goals']}" if r else ('Not recorded' if i<s.week else 'Scheduled')
                    rows.append((i,a,b,score,'Next' if s.week==i else 'Played' if i<s.week else 'Upcoming'))
            l.addWidget(table(['Week','Home club','Away club','Score','Status'],rows),1)
        c.currentIndexChanged.connect(update);update()
    def analytics(self):
        s=self.s;v=s.standings[s.club];n=len(s.history)
        xg=sum(r['xgh'] for r in s.history);xga=sum(r['xga'] for r in s.history)
        self.stats([('WIN RATE',f'{100*v[1]/n:.0f}%' if n else '—',f'{v[1]} wins / {n} games'),('EXPECTED GOALS',f'{xg:.2f}','Model total; uncalibrated'),('GOAL DIFFERENCE',f'{v[4]-v[5]:+d}',f'{v[4]} scored · {v[5]} conceded')])
        f,l=panel('Match-by-match performance');l.addWidget(XGChart(s.history))
        l.addWidget(table(['Week','Opponent','Venue','GF','GA','xG','xGA'],[(r['week'],r['opponent'],r.get('venue','Home'),r['home'],r['away'],f"{r['xgh']:.2f}",f"{r['xga']:.2f}") for r in s.history]),1);self.add(f,1)
        self.add(label(f'Season totals: xG {xg:.2f} · xGA {xga:.2f} · W/D/L {v[1]}/{v[2]}/{v[3]}','sub'))
    def data_hub(self):
        s=self.s;m=s.data_manifest
        self.stats([('DATASET',m.get('rights','fictional').upper(),'Current career'),('LEAGUES',1+len(s.other_leagues),'Simulated together'),('MATCHWEEKS',len(s.schedule),'Managed league')])
        f,l=panel('Local data integration')
        l.addWidget(label('Import an authorized JSON pack or try the built-in fictional sample. A new career starts only after validation and confirmation. Ratings and financial inputs are simulation values, not verified real-world statistics.','sub'))
        l.addWidget(label('Source: '+m.get('name','FUTAVIX fictional demo'),'section'))
        l.addWidget(label('Reference: '+m.get('reference','Built-in test data')+'  •  As of: '+m.get('as_of','n/a'),'sub'))
        if m.get('rights')=='authorized':l.addWidget(label('Permission has been declared by the importer, not independently verified.','sub'))
        def choose(pack):
            names=[c['name'] for c in pack['clubs']]
            name,ok=QInputDialog.getItem(self,'Choose club','Start a new career with',names,0,False)
            if not ok:return
            if QMessageBox.question(self,'New career','Replace the active career? Save your progress first if needed.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)!=QMessageBox.Yes:return
            self.s=start_career(pack,next(c['id'] for c in pack['clubs'] if c['name']==name));self.show_page(11)
        def import_pack():
            path,_=QFileDialog.getOpenFileName(self,'Import data pack','','JSON data pack (*.json)')
            if path:
                try:choose(load_pack(path))
                except (OSError,ValueError,TypeError,KeyError) as e:QMessageBox.warning(self,'Data pack rejected',str(e))
        def choose_world(options):
            display=[f"{pack['league']} ({len(pack['clubs'])} clubs)" for _,pack in options]
            selected,ok=QInputDialog.getItem(self,'Choose league','Start a career in',display,0,False)
            if ok:
                pack=options[display.index(selected)][1]
                clubs=[c['name'] for c in pack['clubs']]
                club,accepted=QInputDialog.getItem(self,'Choose club','Manage',clubs,0,False)
                if accepted and QMessageBox.question(self,'New career','Start one world with all selected leagues? Save your current career first if needed.',QMessageBox.Yes|QMessageBox.No,QMessageBox.No)==QMessageBox.Yes:
                    self.s=start_world_career([p for _,p in options],pack['league'],next(c['id'] for c in pack['clubs'] if c['name']==club));self.show_page(11)
        def import_folder():
            directory=QFileDialog.getExistingDirectory(self,'Choose league pack folder')
            if not directory:return
            try:
                choose_world(load_pack_directory(directory))
            except (OSError,ValueError,TypeError,KeyError) as e:QMessageBox.warning(self,'Data pack folder rejected',str(e))
        def import_archive():
            path,_=QFileDialog.getOpenFileName(self,'Choose league data ZIP','','ZIP archive (*.zip)')
            if not path:return
            try:choose_world(load_pack_archive(path))
            except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile) as e:QMessageBox.warning(self,'Data archive rejected',str(e))
        l.addWidget(btn('Import seven-league data ZIP',import_archive,True));l.addWidget(btn('Import league pack folder',import_folder));l.addWidget(btn('Import one data pack',import_pack));l.addWidget(btn('Try fictional sample league',lambda:choose(parse_pack(example_pack()))));self.add(f)
        f,l=panel('Current competition');ids=m.get('clubs',{})
        l.addWidget(table(['Club','Source ID','Model strength'],[(n,ids.get(n,'Built-in'),v) for n,v in s.club_strengths.items()]),1);self.add(f,1)
    def contracts(self):
        s=self.s
        self.stats([('WEEKLY PAYROLL',f'€{sum(p.wage for p in s.players):,}','All managed players'),('EXPIRING',sum(p.contract_years<=1 for p in s.players),'At end of this season'),('SQUAD SIZE',len(s.players),'Players under contract')])
        t=table(['Player','Role','Age','Seasons left','Weekly wage','Value'],[(p.name,p.position,p.age,p.contract_years,f'€{p.wage:,}',money(p.value)) for p in s.players]);self.add(t,1)
        f,l=panel('Contract negotiation')
        controls=QWidget();cl=QHBoxLayout(controls);cl.setContentsMargins(0,0,0,0)
        wage=QLineEdit();years=QSpinBox();years.setRange(2,5);years.setValue(4)
        for title,w in [('Weekly wage (EUR)',wage),('Seasons including current',years)]:
            c=QVBoxLayout();c.addWidget(label(title,'sub'));c.addWidget(w);cl.addLayout(c,1)
        l.addWidget(controls);status=label('Players may reject lower wages. Expiring players leave at season rollover unless renewed.','sub');l.addWidget(status)
        def set_wage():
            if t.currentRow()>=0:wage.setText(str(s.players[t.currentRow()].wage))
        t.itemSelectionChanged.connect(set_wage)
        if s.players:t.selectRow(0);set_wage()
        def renew():
            if t.currentRow()<0:return
            try:
                if s.renew(t.currentRow(),int(wage.text()),years.value()):self.show_page(12)
                else:status.setText('Renewal rejected. Match the existing wage or offer more.')
            except ValueError as e:status.setText(str(e))
        def sell():
            if t.currentRow()<0:return
            try:
                s.sell(t.currentRow());self.show_page(12)
            except ValueError as e:status.setText(str(e))
        buttons=QWidget();bl=QHBoxLayout(buttons);bl.setContentsMargins(0,0,0,0);bl.addWidget(btn('Submit renewal',renew,True));bl.addWidget(btn('Sell to funded rival',sell));l.addWidget(buttons);self.add(f)
    def medical(self):
        s=self.s;injured=[p for p in s.players if p.injury_weeks]
        self.stats([('AVAILABLE',len(s.players)-len(injured),'Match selection'),('INJURED',len(injured),'Automatically excluded'),('AVERAGE FITNESS',f'{sum(p.fitness for p in s.players)//len(s.players)}%','Squad readiness')])
        f,l=panel('Availability report');l.addWidget(table(['Player','Position','Fitness','Availability','Weeks out'],[(p.name,p.position,f'{p.fitness}%', 'Injured' if p.injury_weeks else 'Fit',p.injury_weeks) for p in sorted(s.players,key=lambda p:(-p.injury_weeks,p.fitness))]),1);self.add(f,1)
        self.add(label('Rest and training affect fitness. Injury timers advance with matches; injured players cannot train attack/defense or start. The starting lineup is repaired before kickoff when necessary.','sub'))
        controls=QWidget();cl=QHBoxLayout(controls);cl.setContentsMargins(0,0,0,0)
        def recover():
            try:s.train('Recovery');self.show_page(13)
            except ValueError as e:QMessageBox.information(self,'Recovery',str(e))
        b=btn('Recovery session',recover,True);b.setEnabled(s.sessions<2 and not s.finished);cl.addWidget(b);cl.addWidget(btn('Refresh fit lineup',self.auto_lineup));self.add(controls)
    def rival_clubs(self):
        s=self.s;self.stats([('OPPONENTS',len(s.club_strengths)-1,'League competitors'),('FULL ROSTERS',len(s.rivals),'Simulated opposition'),('AI PLAYERS',sum(len(r) for r in s.rivals.values()),'Persistent players')])
        self.add(label('Rival managers choose fit lineups, update strength, pay wages and may recruit free agents every fourth matchweek. Older imported saves without rosters retain their static summaries.','sub'))
        c=QComboBox()
        for name in s.club_strengths:
            if name!=s.club:c.addItem(name)
        self.add(c)
        f,l=panel('Club overview');self.add(f,1)
        def refresh():
            while l.count()>1:
                item=l.takeAt(1)
                if item.widget():old=item.widget();old.setParent(None);old.deleteLater()
            name=c.currentText();roster=s.rivals.get(name,[])
            l.addWidget(label(f'Strength {s.club_strengths[name]}  ·  Budget {money(s.rival_budgets[name])}' if name in s.rival_budgets else f'Static strength {s.club_strengths[name]}','section'))
            l.addWidget(table(['Player','Position','Age','Rating','Fitness','Contract','Availability'],[(p.name,p.position,p.age,p.rating,f'{p.fitness}%',p.contract_years,f'Out {p.injury_weeks}w' if p.injury_weeks else 'Fit') for p in roster]),1)
        c.currentTextChanged.connect(refresh);refresh()
    def inbox(self):
        s=self.s;self.stats([('CAREER MESSAGES',len(s.news),'Persistent log'),('TRANSFERS',sum(n['category']=='Transfer' for n in s.news),'Market activity'),('MEDICAL',sum(n['category']=='Medical' for n in s.news),'Injury reports')])
        t=table(['Season','Week','Category','Message'],[(n['season'],n['week'],n['category'],n['message']) for n in reversed(s.news)])
        t.horizontalHeader().setSectionResizeMode(3,QHeaderView.Stretch)
        for j in range(3):t.horizontalHeader().setSectionResizeMode(j,QHeaderView.ResizeToContents)
        self.add(t,1)
def main():
    app=QApplication(sys.argv);app.setStyle('Fusion');app.setStyleSheet(STYLE)
    s=Career();capture='--capture' in sys.argv
    if capture:
        for _ in range(14):s.simulate()
        s.next_season()
        for _ in range(8):s.simulate()
    window=Window(s);window.show()
    if capture:
        path=Path(sys.argv[sys.argv.index('--capture')+1]);path.mkdir(parents=True,exist_ok=True)
        app.processEvents()
        for i,name in enumerate(FILES):
            window.s=start_career(parse_pack(example_pack()),'fx-demo-club-1') if name=='data-hub' else s
            window.show_page(i);app.processEvents();window.grab().save(str(path/(name+'.png')))
        return 0
    return app.exec_()
if __name__=='__main__':sys.exit(main())
