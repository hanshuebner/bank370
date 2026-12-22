// An IBM 3277 display, 24 lines of 80 characters. Screen is the terminal itself; terminal.html draws it.
'use strict';
const EBCDIC="                                                                 \u00a0\u00e2\u00e4\u00e0\u00e1\u00e3\u00e5\u00e7\u00f1\u00a2.<(+|&\u00e9\u00ea\u00eb\u00e8\u00ed\u00ee\u00ef\u00ec\u00df!$*);\u00ac-/\u00c2\u00c4\u00c0\u00c1\u00c3\u00c5\u00c7\u00d1\u00a6,%_>?\u00f8\u00c9\u00ca\u00cb\u00c8\u00cd\u00ce\u00cf\u00cc`:#@'=\"\u00d8abcdefghi\u00ab\u00bb\u00f0\u00fd\u00fe\u00b1\u00b0jklmnopqr\u00aa\u00ba\u00e6\u00b8\u00c6\u00a4\u00b5~stuvwxyz\u00a1\u00bf\u00d0\u00dd\u00de\u00ae^\u00a3\u00a5\u00b7\u00a9\u00a7\u00b6\u00bc\u00bd\u00be[]\u00af\u00a8\u00b4\u00d7{ABCDEFGHI\u00ad\u00f4\u00f6\u00f2\u00f3\u00f5}JKLMNOPQR\u00b9\u00fb\u00fc\u00f9\u00fa\u00ff\\\u00f7STUVWXYZ\u00b2\u00d4\u00d6\u00d2\u00d3\u00d50123456789\u00b3\u00db\u00dc\u00d9\u00da ";
const TO={};for(let i=255;i>=64;i--)if(EBCDIC[i]!==' '||i===64)TO[EBCDIC[i]]=i;
const HEX=[0x40,0xC1,0xC2,0xC3,0xC4,0xC5,0xC6,0xC7,0xC8,0xC9,0x4A,0x4B,0x4C,0x4D,0x4E,0x4F,0x50,0xD1,0xD2,0xD3,0xD4,0xD5,0xD6,0xD7,0xD8,0xD9,0x5A,0x5B,0x5C,0x5D,0x5E,0x5F,
  0x60,0x61,0xE2,0xE3,0xE4,0xE5,0xE6,0xE7,0xE8,0xE9,0x6A,0x6B,0x6C,0x6D,0x6E,0x6F,0xF0,0xF1,0xF2,0xF3,0xF4,0xF5,0xF6,0xF7,0xF8,0xF9,0x7A,0x7B,0x7C,0x7D,0x7E,0x7F];
const AID={ENTER:0x7D,CLEAR:0x6D,PA1:0x6C,PA2:0x6E,PA3:0x6B,PF1:0xF1,PF2:0xF2,PF3:0xF3,PF4:0xF4,PF5:0xF5,PF6:0xF6,PF7:0xF7,PF8:0xF8,PF9:0xF9,PF10:0x7A,PF11:0x7B,PF12:0x7C,
  PF13:0xC1,PF14:0xC2,PF15:0xC3,PF16:0xC4,PF17:0xC5,PF18:0xC6,PF19:0xC7,PF20:0xC8,PF21:0xC9,PF22:0x4A,PF23:0x4B,PF24:0x4C};
const N=1920,PROT=0x20,MDT=0x01;
class Screen{
  constructor(send){this.send=send;this.ch=new Uint8Array(N);this.at=new Int16Array(N).fill(-1);this.cur=0;this.locked=false;this.aid=0x60;this.insert=false;this.bell=0;this.wait=[];}
  wrap(p){return (p%N+N)%N}
  start(p){for(let i=0;i<N;i++){const q=this.wrap(p-i);if(this.at[q]>=0)return q}return -1}
  attr(p){const s=this.start(p);return s<0?0:this.at[s]}
  fixed(p){return this.at[p]>=0||(this.attr(p)&PROT)!==0}
  modified(p){const s=this.start(p);if(s>=0)this.at[s]|=MDT}
  end(p){for(let i=1;i<N;i++){const q=this.wrap(p+i);if(this.at[q]>=0)return this.wrap(q-1)}return this.start(p)<0?N-1:this.wrap(p-1)}
  next(p){for(let i=0;i<N;i++){const q=this.wrap(p+i);if(this.at[q]>=0&&!(this.at[q]&PROT)&&this.at[this.wrap(q+1)]<0)return this.wrap(q+1)}return 0}
  back(p){for(let i=2;i<=N+1;i++){const q=this.wrap(p-i);if(this.at[q]>=0&&!(this.at[q]&PROT)&&this.at[this.wrap(q+1)]<0)return this.wrap(q+1)}return 0}
  // ---- from the machine ----
  receive(r){
    const c=r[0];
    if(c===0xF1||c===0x01)this.write(r,this.cur);
    else if([0xF5,0x05,0x7E,0x0D].includes(c)){this.ch.fill(0);this.at.fill(-1);this.cur=0;this.write(r,0)}
    else if(c===0x6F||c===0x0F){
      for(let p=0;p<N;p++)if(!this.fixed(p))this.ch[p]=0;
      for(let p=0;p<N;p++)if(this.at[p]>=0&&!(this.at[p]&PROT))this.at[p]&=~MDT;
      this.cur=this.next(0);this.unlock()
    }
    else if(c===0xF2||c===0x02)this.send(this.whole());
    else if([0xF6,0x06,0x6E,0x0E].includes(c))this.send(this.changes());
  }
  write(r,p){
    if(r.length<2)return;
    const wcc=r[1];let i=2,data=false,cur=this.cur;
    const addr=()=>{const a=r[i++],b=r[i++];return this.wrap((a&0xC0)?(a&63)<<6|b&63:(a&63)<<8|b)};
    const put=c=>{this.at[p]=-1;this.ch[p]=c;p=this.wrap(p+1)};
    if(wcc&1)for(let q=0;q<N;q++)if(this.at[q]>=0)this.at[q]&=~MDT;
    while(i<r.length){
      const o=r[i++];let was=data;data=false;
      if(o===0x11)p=addr();
      else if(o===0x1D){this.ch[p]=0;this.at[p]=r[i++]&0x3F;p=this.wrap(p+1)}
      else if(o===0x29||o===0x2C){
        const n=r[i++];let a=o===0x2C&&this.at[p]>=0?this.at[p]:0;
        for(let k=0;k<n;k++){if(r[i]===0xC0)a=r[i+1]&0x3F;i+=2}
        if(o===0x29||this.at[p]>=0){this.ch[p]=0;this.at[p]=a}p=this.wrap(p+1)
      }
      else if(o===0x28)i+=2;
      else if(o===0x13)cur=p;
      else if(o===0x05){
        let q=p;for(;q<N;q++){if(this.at[q]>=0){if(!(this.at[q]&PROT))break;was=false}else if(was)this.ch[q]=0}
        p=q<N?this.wrap(q+1):0
      }
      else if(o===0x3C){const to=addr();let c=r[i++];if(c===0x08)c=r[i++];do put(c);while(p!==to)}
      else if(o===0x12){const to=addr();do{if(!this.fixed(p))this.ch[p]=0;p=this.wrap(p+1)}while(p!==to)}
      else{put(o===0x08?r[i++]:o);data=true}
    }
    this.cur=cur;
    if(wcc&4)this.bell++;
    if(wcc&2)this.unlock();
  }
  unlock(){this.locked=false;this.aid=0x60;while(this.wait.length&&!this.locked){const f=this.wait.shift();f()}}
  // ---- to the machine ----
  where(p){return [HEX[p>>6],HEX[p&63]]}
  changes(){
    const out=[this.aid,...this.where(this.cur)];
    if([0x6D,0x6C,0x6E,0x6B].includes(this.aid))return Uint8Array.of(this.aid);
    let any=false;
    for(let s=0;s<N;s++)if(this.at[s]>=0){
      any=true;if(!(this.at[s]&MDT))continue;
      out.push(0x11,...this.where(this.wrap(s+1)));
      for(let i=1;i<N;i++){const q=this.wrap(s+i);if(this.at[q]>=0)break;if(this.ch[q])out.push(this.ch[q])}
    }
    if(!any)for(const c of this.ch)if(c)out.push(c);
    return Uint8Array.from(out);
  }
  whole(){
    const out=[this.aid,...this.where(this.cur)];
    for(let p=0;p<N;p++)if(this.at[p]>=0)out.push(0x1D,HEX[this.at[p]]);else out.push(this.ch[p]);
    return Uint8Array.from(out);
  }
  // ---- the keyboard ----
  later(f){if(this.locked){if(this.wait.length<500)this.wait.push(f);return true}return false}
  press(k){
    if(k==='RESET'){this.wait=[];this.locked=false;this.insert=false;return}
    if(this.later(()=>this.press(k)))return;
    if(AID[k]){
      this.aid=AID[k];if(k==='CLEAR'){this.ch.fill(0);this.at.fill(-1);this.cur=0}
      this.locked=true;this.insert=false;this.send(this.changes());return
    }
    const p=this.cur;
    if(k==='LEFT')this.cur=this.wrap(p-1);else if(k==='RIGHT')this.cur=this.wrap(p+1);
    else if(k==='UP')this.cur=this.wrap(p-80);else if(k==='DOWN')this.cur=this.wrap(p+80);
    else if(k==='TAB')this.cur=this.next(p);else if(k==='BACKTAB')this.cur=this.back(p);
    else if(k==='HOME')this.cur=this.next(0);else if(k==='INSERT')this.insert=!this.insert;
    else if(k==='BACKSPACE'){const q=this.wrap(p-1);if(!this.fixed(q)){this.cur=q;this.erase(q)}}
    else if(k==='DELETE'){if(!this.fixed(p))this.erase(p)}
    else if(k==='ERASE'&&!this.fixed(p)){const e=this.end(p);for(let q=p;;q=this.wrap(q+1)){this.ch[q]=0;if(q===e)break}this.modified(p)}
  }
  erase(p){const e=this.end(p);for(let q=p;q!==e;q=this.wrap(q+1))this.ch[q]=this.ch[this.wrap(q+1)];this.ch[e]=0;this.modified(p)}
  type(c){
    if(c==='\n'){this.press('ENTER');return}
    const b=TO[c];if(!b||this.later(()=>this.type(c)))return;
    const p=this.cur;if(this.fixed(p)){this.bell++;return}
    if(this.insert){
      const e=this.end(p);let q=p;while(this.ch[q]&&q!==e)q=this.wrap(q+1);
      if(this.ch[q]){this.bell++;return}
      for(;q!==p;q=this.wrap(q-1))this.ch[q]=this.ch[this.wrap(q-1)]
    }
    this.ch[p]=b;this.modified(p);this.cur=this.wrap(p+1);
    const a=this.at[this.cur];if(a>=0)this.cur=(a&0x30)===0x30?this.next(this.cur):this.wrap(this.cur+1)
  }
  // ---- for drawing ----
  text(){let s='';for(let r=0;r<24;r++){for(let c=0;c<80;c++){const p=r*80+c;s+=this.at[p]>=0||(this.attr(p)&0x0C)===0x0C?' ':EBCDIC[this.ch[p]]}s+='\n'}return s}
}
if(typeof module!=='undefined')module.exports={Screen,EBCDIC,TO};
