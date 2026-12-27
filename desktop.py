"""Small desktop UI; the CLI remains the testable execution engine."""
import json
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from tuner import Adb, apply, restore, KEYS, STATE

class Window:
    def __init__(self, root):
        self.root=root; root.title('Quest Tuner · developer preview'); root.geometry('700x580'); root.minsize(580,460)
        self.results=queue.Queue(); self.busy=False
        root.columnconfigure(0,weight=1); root.rowconfigure(0,weight=1)
        frame=ttk.Frame(root,padding=18); frame.grid(sticky='nsew'); frame.columnconfigure(0,weight=1); frame.rowconfigure(6,weight=1)
        ttk.Label(frame,text='Quest Tuner',font=('TkDefaultFont',22,'bold')).grid(sticky='w')
        ttk.Label(frame,text='Quest 3S · USB debugging · device-wide experimental overrides',wraplength=620).grid(sticky='w',pady=(0,12))
        controls=ttk.Frame(frame); controls.grid(sticky='ew'); controls.columnconfigure(1,weight=1)
        ttk.Label(controls,text='Profile').grid(row=0,column=0,sticky='w'); self.profile=tk.StringVar(value='balanced'); ttk.Combobox(controls,textvariable=self.profile,values=['comfort','balanced','detail'],state='readonly').grid(row=0,column=1,sticky='ew',padx=8)
        ttk.Label(controls,text='Headset serial (optional)').grid(row=1,column=0,sticky='w'); self.serial=tk.StringVar(); ttk.Entry(controls,textvariable=self.serial).grid(row=1,column=1,sticky='ew',padx=8,pady=8)
        self.status=tk.StringVar(value='Connect your Quest and authorize USB debugging. Preview does not modify settings.'); ttk.Label(frame,textvariable=self.status,wraplength=620).grid(sticky='w',pady=8)
        actions=ttk.Frame(frame); actions.grid(sticky='ew'); self.buttons=[]
        for name,action in [('Inspect','inspect'),('Preview','preview'),('Apply…','apply'),('Restore saved settings','restore')]:
            b=ttk.Button(actions,text=name,command=lambda a=action:self.start(a)); b.pack(side='left',padx=(0,6)); self.buttons.append(b)
        ttk.Label(frame,text='Operation output (readback ≠ effective headset performance)').grid(sticky='w',pady=(12,3))
        self.output=tk.Text(frame,wrap='word',height=16,state='disabled'); self.output.grid(sticky='nsew')
        root.protocol('WM_DELETE_WINDOW',self.close); root.after(100,self.poll)
    def close(self):
        if self.busy: messagebox.showwarning('Operation in progress','Wait for the operation or rollback to finish.'); return
        if STATE.exists() and not messagebox.askyesno('Saved session active','Overrides may remain active. Close without restoring?'): return
        self.root.destroy()
    def start(self, action):
        if self.busy:return
        if action=='apply' and not messagebox.askyesno('Apply global overrides?', 'Close the VR experience first. Settings may affect other apps and increase discomfort, heat and battery drain. Restore after testing. Continue?'):return
        profile=self.profile.get(); serial=self.serial.get().strip() or None
        self.busy=True; self.status.set('Working…'); [b.config(state='disabled') for b in self.buttons]
        def work():
            try:
                adb=Adb(serial)
                if action=='inspect': result={'identity':adb.identity(),'properties':{k:adb.get(k) for k in KEYS},'pending_restore':STATE.exists()}
                elif action=='restore':result=restore(adb)
                else:result=apply(adb,profile,commit=action=='apply')
                self.results.put((True,result))
            except Exception as e:self.results.put((False,str(e)))
        threading.Thread(target=work,daemon=True).start()
    def poll(self):
        try: ok,result=self.results.get_nowait()
        except queue.Empty: pass
        else:
            self.output.config(state='normal');self.output.delete('1.0','end');self.output.insert('1.0',json.dumps(result,indent=2));self.output.config(state='disabled')
            self.status.set(('Operation completed' if ok else 'Operation failed; inspect output')+(' · saved restore session exists' if STATE.exists() else ' · no pending session'))
            self.busy=False;[b.config(state='normal') for b in self.buttons]
        self.root.after(100,self.poll)

if __name__=='__main__':
    root=tk.Tk();Window(root);root.mainloop()
