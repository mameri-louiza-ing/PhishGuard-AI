import sys, sqlite3, csv
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from engine import train, analyze

STYLE='''QWidget {background:#101827;color:#e5edf7;font-family:Segoe UI;font-size:14px;} QLabel#heading {font-size:29px;font-weight:bold;} QLabel#muted {color:#9aacc3;} QFrame#panel {background:#19263a;border:1px solid #30435b;border-radius:12px;} QPushButton {background:#233650;border:0;border-radius:8px;padding:12px;text-align:left;} QPushButton:hover {background:#345477;} QPushButton#primary {background:#087f9c;font-weight:bold;text-align:center;} QPlainTextEdit,QTableWidget {background:#111d30;border:1px solid #34475f;border-radius:8px;padding:8px;} QHeaderView::section {background:#233650;color:white;padding:8px;border:0;} QProgressBar {border:0;background:#30435b;border-radius:7px;text-align:center;} QProgressBar::chunk {background:#22b8cf;border-radius:7px;}'''
class Window(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle('PhishGuard AI | Security Lab'); self.resize(1150,740); self.models=train(); self.db=sqlite3.connect(Path(__file__).with_name('history.sqlite3')); self.db.execute('CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY, stamp TEXT, kind TEXT, score INTEGER, level TEXT, indicators TEXT)'); self.db.commit()
        root=QWidget(); self.setCentralWidget(root); layout=QHBoxLayout(root); layout.setContentsMargins(18,18,18,18); layout.setSpacing(22)
        nav=QVBoxLayout(); brand=QLabel('PHISHGUARD AI'); brand.setStyleSheet('font-size:22px;font-weight:bold;color:#43d5e8'); nav.addWidget(brand); nav.addWidget(QLabel('CYBERSECURITY / LAB')); nav.addSpacing(28); self.stack=QStackedWidget()
        for i,name in enumerate(['Tableau de bord','Analyse URL','Analyse email','Historique','À propos']):
            b=QPushButton(name); b.clicked.connect(lambda _,n=i:self.navigate(n)); nav.addWidget(b)
        nav.addStretch(); nav.addWidget(QLabel('● Analyse locale • Hors ligne')); side=QWidget(); side.setFixedWidth(220); side.setLayout(nav); layout.addWidget(side); layout.addWidget(self.stack,1)
        self.dashboard=QWidget(); self.stack.addWidget(self.dashboard); self.dash=QVBoxLayout(self.dashboard); self.heading(self.dash,'Centre de sécurité','Vue générale des analyses réalisées sur cet ordinateur.'); self.stats=QHBoxLayout(); self.dash.addLayout(self.stats); self.summary=QLabel(); self.summary.setWordWrap(True); self.dash.addWidget(self.summary); self.dash.addStretch()
        for kind in ['URL','Email']: self.stack.addWidget(self.scan_page(kind))
        page=QWidget(); l=QVBoxLayout(page); self.heading(l,'Historique des analyses','Les contenus saisis ne sont pas conservés.'); self.table=QTableWidget(0,5); self.table.setHorizontalHeaderLabels(['Date','Type','Score','Risque','Indicateurs']); self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers); l.addWidget(self.table); buttons=QHBoxLayout(); b=QPushButton('Exporter CSV'); b.clicked.connect(self.export); buttons.addWidget(b); b=QPushButton('Effacer historique'); b.clicked.connect(self.clear); buttons.addWidget(b); l.addLayout(buttons); self.stack.addWidget(page)
        page=QWidget(); l=QVBoxLayout(page); self.heading(l,'À propos','Prototype pédagogique de détection du phishing'); info=QLabel('Modèle : TF-IDF caractères + régression logistique.\n\nDeux modèles entraînés localement sur des exemples synthétiques. Le score combine le modèle et des indicateurs heuristiques. Il ne représente pas une probabilité calibrée.\n\nAucune URL visitée, aucune donnée envoyée sur Internet. Un risque faible ne garantit pas la sécurité. Ne saisissez pas de secrets.'); info.setWordWrap(True); l.addWidget(info); l.addStretch(); self.stack.addWidget(page); self.navigate(0)
    def heading(self,l,title,subtitle):
        a=QLabel(title); a.setObjectName('heading'); l.addWidget(a); a=QLabel(subtitle); a.setObjectName('muted'); a.setWordWrap(True); l.addWidget(a); l.addSpacing(16)
    def scan_page(self,kind):
        page=QWidget(); l=QVBoxLayout(page); self.heading(l,'Analyse '+kind,'Analyse statique locale, sans ouvrir les liens.'); entry=QPlainTextEdit(); entry.setPlaceholderText('https://documentation.example/accueil' if kind=='URL' else 'Collez le texte du message ici (sans données personnelles).'); entry.setMaximumHeight(170); l.addWidget(entry); b=QPushButton('Lancer l’analyse'); b.setObjectName('primary'); l.addWidget(b); result=QLabel('En attente d’une analyse'); result.setStyleSheet('font-size:22px;font-weight:bold'); l.addWidget(result); bar=QProgressBar(); bar.setRange(0,100); bar.setValue(0); l.addWidget(bar); details=QLabel(''); details.setWordWrap(True); l.addWidget(details); l.addStretch()
        def run():
            try: score,level,flags,prob=analyze(self.models,kind,entry.toPlainText())
            except ValueError as e: QMessageBox.warning(self,'Saisie',str(e)); return
            result.setText(f'Risque {level} — {score}/100'); result.setStyleSheet('font-size:22px;font-weight:bold;color:'+{'Faible':'#5ee0a0','Modéré':'#f5c66a','Élevé':'#ff8190'}[level]); bar.setValue(score); details.setText('Indicateurs :\n'+ ('\n'.join('• '+x for x in flags) if flags else 'Aucun indicateur heuristique détecté.')+'\n\nVérifiez toujours la source par un canal indépendant.'); self.db.execute('INSERT INTO scans(stamp,kind,score,level,indicators) VALUES(?,?,?,?,?)',(datetime.now().isoformat(timespec='seconds'),kind,score,level,'; '.join(flags))); self.db.commit()
        b.clicked.connect(run); return page
    def navigate(self,n):
        self.stack.setCurrentIndex(n)
        if n==0:
            while self.stats.count():
                w=self.stats.takeAt(0).widget(); w.deleteLater()
            total=self.db.execute('SELECT COUNT(*) FROM scans').fetchone()[0]
            for name,num in [('Analyses',total)]+[(x,self.db.execute('SELECT COUNT(*) FROM scans WHERE level=?',(x,)).fetchone()[0]) for x in ['Faible','Modéré','Élevé']]:
                f=QFrame(); f.setObjectName('panel'); l=QVBoxLayout(f); l.addWidget(QLabel(name)); a=QLabel(str(num)); a.setStyleSheet('font-size:34px;font-weight:bold;color:#43d5e8'); l.addWidget(a); self.stats.addWidget(f)
            self.summary.setText('Utilisez les modules URL et Email pour identifier des signaux suspects.\n\nCe prototype ne remplace pas une solution de sécurité professionnelle.')
        if n==3:
            rows=self.rows(); self.table.setRowCount(len(rows))
            for i,row in enumerate(rows):
                for j,v in enumerate(row): self.table.setItem(i,j,QTableWidgetItem(str(v)))
    def rows(self): return self.db.execute('SELECT stamp,kind,score,level,indicators FROM scans ORDER BY id DESC').fetchall()
    def export(self):
        path,_=QFileDialog.getSaveFileName(self,'Exporter','analyses.csv','CSV (*.csv)')
        if path:
            try:
                with open(path,'w',encoding='utf-8-sig',newline='') as f: w=csv.writer(f,delimiter=';'); w.writerow(['Date','Type','Score','Risque','Indicateurs']); w.writerows(self.rows())
            except OSError as e: QMessageBox.warning(self,'Export',str(e)); return
            QMessageBox.information(self,'Export','Export terminé.')
    def clear(self):
        if QMessageBox.question(self,'Confirmation','Effacer toutes les analyses ?')==QMessageBox.StandardButton.Yes: self.db.execute('DELETE FROM scans'); self.db.commit(); self.navigate(3)
    def closeEvent(self,event): self.db.close(); super().closeEvent(event)
if __name__=='__main__':
    app=QApplication(sys.argv); app.setStyleSheet(STYLE); w=Window(); w.show(); sys.exit(app.exec())
