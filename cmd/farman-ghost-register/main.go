package main

import (
 "context"
 "encoding/json"
 "fmt"
 "os"
 "github.com/max-zit/rmmzit/internal/store"
)

type entry struct {
 Name string
 Shell string
 Body string
 Timeout int
 Days []int
 Minute int
 Target store.ScriptTarget
}

func run() error {
 ctx := context.Background()
 db := os.Getenv("RMMZIT_DB")
 if db == "" { return fmt.Errorf("RMMZIT_DB required") }
 var entries []entry
 if err := json.NewDecoder(os.Stdin).Decode(&entries); err != nil { return err }
 st, err := store.Open(ctx, db)
 if err != nil { return err }
 defer st.Close()
 existing, err := st.LibScripts(ctx)
 if err != nil { return err }
 for _, e := range entries {
  if e.Name == "" || e.Body == "" || (e.Shell != "bash" && e.Shell != "powershell") || e.Timeout < 5 || e.Timeout > 1500 { return fmt.Errorf("invalid script specification") }
  if len(e.Days)>0 {
   if e.Target.Empty() || e.Minute<0 || e.Minute>=1440 { return fmt.Errorf("invalid schedule") }
   for _, d := range e.Days { if d<0 || d>6 { return fmt.Errorf("invalid weekday") } }
  }
  x := store.LibScript{Name:e.Name, Shell:e.Shell, Body:e.Body, Timeout:e.Timeout, Description:"Farman managed Ghost lifecycle", UpdatedBy:"farman-postinstall"}
  for _, old := range existing { if old.Name==e.Name { if old.UpdatedBy!="farman-postinstall" { return fmt.Errorf("script name collision: %s",e.Name) }; x.ID=old.ID; break } }
  if err:=st.SaveLibScript(ctx,&x); err!=nil { return err }
  if err:=st.Audit(ctx,"farman-postinstall","local","library.save",fmt.Sprintf("script:%d",x.ID),x.Name); err!=nil { return err }
  fmt.Printf("script_id=%d name=%s\n",x.ID,x.Name)
  if len(e.Days)==0 { continue }
  schedules,err:=st.Schedules(ctx,x.ID)
  if err!=nil { return err }
  target,_:=json.Marshal(e.Target)
  days,_:=json.Marshal(e.Days)
  found:=false
  for _, sc:=range schedules {
   t,_:=json.Marshal(sc.Target); d,_:=json.Marshal(sc.Days)
   if sc.Minute==e.Minute && string(t)==string(target) && string(d)==string(days) {
    found=true
    fmt.Printf("schedule_id=%d existing enabled=%t\n",sc.ID,sc.Enabled)
   }
  }
  if !found {
   sc:=store.ScriptSchedule{ScriptID:x.ID,Target:e.Target,Days:e.Days,Minute:e.Minute,CreatedBy:"farman-postinstall"}
   if err:=st.AddSchedule(ctx,&sc);err!=nil{return err}
   if err:=st.Audit(ctx,"farman-postinstall","local","schedule.add",fmt.Sprintf("schedule:%d",sc.ID),x.Name);err!=nil{return err}
   fmt.Printf("schedule_id=%d created\n",sc.ID)
  }
 }
 return nil
}

func main(){if err:=run();err!=nil{fmt.Fprintln(os.Stderr,err);os.Exit(1)}}
