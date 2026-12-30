"""CoreFlow beta: personal reflection, not a clinical tool."""
import json
from datetime import datetime, date, timedelta, timezone
from uuid import uuid4
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="CoreFlow · Find your balance", page_icon="🌿", layout="wide", initial_sidebar_state="collapsed")

CSS = """
<style>
.block-container{max-width:1050px;padding-top:1.4rem;padding-bottom:5rem}
[data-testid="stAppViewContainer"]{background:linear-gradient(165deg,#F0F5EF 0%,#F8F8F3 42%,#F7F8F4 100%)}
h1,h2,h3{color:#25483F;letter-spacing:-.035em}
h1{font-size:2.25rem!important}h2{font-size:1.45rem!important}
[data-testid="stMetric"]{background:white;border:1px solid #e4eae3;border-radius:16px;padding:15px}
[data-testid="stVerticalBlockBorderWrapper"]>div{border-radius:18px!important}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{background:#376d60;border-color:#376d60;border-radius:12px}
.stButton>button{border-radius:12px}
[data-testid="stAlert"]{border-radius:12px}
.cf-hero{padding:28px 30px;border-radius:24px;background:linear-gradient(115deg,#245c51,#448878);color:#fff;margin-bottom:16px}
.cf-hero h1{color:#fff!important;margin:0;font-size:2.5rem!important}.cf-hero p{font-size:1.05rem;color:#e7f5ec;margin:.4rem 0 0}
.cf-eyebrow{font-size:.77rem;text-transform:uppercase;letter-spacing:.16em;font-weight:700;color:#badbd0}
.cf-card{background:#fff;border:1px solid #e3ebe4;border-radius:17px;padding:20px;margin-bottom:12px}
.cf-card h3{margin-top:0}.cf-card p{color:#516a61}
.cf-quote{border-left:4px solid #8bbda7;padding:10px 18px;background:#eef5ee;border-radius:0 12px 12px 0;color:#365f51}
.cf-caption{color:#647a70;font-size:.91rem}
@media(max-width:640px){.block-container{padding-left:1rem;padding-right:1rem;padding-top:.8rem}.cf-hero{padding:20px;border-radius:18px}.cf-hero h1{font-size:1.9rem!important}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

ZONES=["Work & contribution","Family & relationships","Health & body","Learning & growth","Creativity & passion","Rest & recovery","Social connection","Digital habits"]
EMOTIONS=["Calm","Joy","Interest","Hope","Confidence","Gratitude","Love","Anxiety","Fear","Frustration","Sadness","Anger","Guilt","Shame","Loneliness","Overwhelmed","Neutral"]
PRACTICES={
 "Reset with breath": ["Sit comfortably and soften your shoulders.","Breathe gently: inhale for 4 counts, exhale for 6 counts, for about one minute.","Notice one thing you can influence next. No need to force calm."],
 "Return to the present": ["Name five things you can see.","Notice four things you can feel, three you can hear, two you can smell and one you can taste.","Pick one small action for the next ten minutes."],
 "Close an open loop": ["Name one unfinished task.","Write the smallest possible next step, or decide when to revisit it.","Give yourself permission to leave the task for now."],
 "Reconnect with purpose": ["Think of a moment you felt useful, caring or deeply engaged.","Name the value that made it meaningful.","Choose one small action today that expresses that value."],
 "Uncertainty to action": ["Write what feels uncertain.","Separate what is within your control from what isn't.","Choose a specific, manageable next action; allow the rest to remain uncertain."]
}
THEORY=[
 ("Zones", "A Zone is an identity-attached area of life, such as work, relationships or health. Use Zones to notice where your attention and effort go.","Working model"),
 ("Core", "The Core represents your stable sense of self and personally meaningful values. 'Core connection' is a reflection metaphor, not a measured energy channel.","Interpretive concept"),
 ("Energy demand", "The felt need for rest, stimulation, connection or progress. This is a self-report concept, not physical energy.","Working model"),
 ("Saturation", "When sustained effort feels counterproductive, a change of task or a break may help. Track this rather than assuming a universal law.","Testable hypothesis"),
 ("Open loops", "Unfinished tasks may keep drawing attention. Writing the next action can reduce the burden of remembering.","Practical hypothesis"),
 ("Conscious energy", "The broader theory proposes consciousness as energy transfer. This is not established physics or neuroscience and is not needed for the wellbeing practices.","Speculative hypothesis"),
]

# Supabase is required for cloud persistence and user-isolated records.
try:
    URL=st.secrets.get("SUPABASE_URL","")
    KEY=st.secrets.get("SUPABASE_ANON_KEY","")
except Exception:
    URL=KEY=""
configured=bool(URL and KEY)

if "records" not in st.session_state: st.session_state.records=[]
if "auth" not in st.session_state: st.session_state.auth=None
if "sb" not in st.session_state: st.session_state.sb=None
if "page" not in st.session_state: st.session_state.page="Home"
if "pending_email" not in st.session_state: st.session_state.pending_email=""


def client():
    if not configured:return None
    if st.session_state.sb is None:
        from supabase import create_client
        st.session_state.sb=create_client(URL,KEY)
    return st.session_state.sb


def user():
    a=st.session_state.auth
    return a["id"] if a else None


def sync():
    if not user():return
    try:
        r=client().table("coreflow_records").select("id,kind,payload,created_at").order("created_at",desc=False).limit(2000).execute()
        st.session_state.records=r.data or []
    except Exception as ex:st.error("Could not load your data. Please sign in again or check your connection.")


def add(kind,payload):
    payload={**payload,"recorded_at":datetime.now(timezone.utc).isoformat()}
    if user():
        try:
            client().table("coreflow_records").insert({"user_id":user(),"kind":kind,"payload":payload}).execute()
            sync()
            return True
        except Exception:
            st.error("Could not save. Your entry was not stored. Please retry.")
            return False
    st.session_state.records.append({"id":str(uuid4()),"kind":kind,"payload":payload,"created_at":payload["recorded_at"]})
    return True


def remove(rid):
    if user():
        try:client().table("coreflow_records").delete().eq("id",rid).execute();sync()
        except Exception:st.error("Delete failed.")
    else:st.session_state.records=[r for r in st.session_state.records if r["id"]!=rid]


def rows(kind):return [r for r in st.session_state.records if r["kind"]==kind]


def index(c):
    # Reflective heuristic, not a validated scientific or clinical measurement.
    return max(0,min(100,round(c["energy"]*6+(10-c["demand"])*2+(10-c["uncertainty"])+(10 if c["mode"]=="Values-connected" else 5 if c["mode"]=="Mixed" else 0)-4*len(c.get("signs",[])))))


def suggestions(c):
    out=[]
    if c["energy"]<=3:out.append(("Restore before you push", "Consider rest, water, food or a gentle pause before another demanding task.","Reset with breath"))
    if c["uncertainty"]>=7:out.append(("Make uncertainty smaller", "Separate what you can influence from what you cannot. Choose one action.","Uncertainty to action"))
    if len(c.get("signs",[]))>=3:out.append(("You may need a change of pace", "Step out of the current Zone and give yourself a real break.","Return to the present"))
    if c["demand"]>=7:out.append(("Find the need beneath the urge", "Is it rest, reassurance, progress or connection? Name it before acting.","Reconnect with purpose"))
    if not out:out.append(("Protect this moment", "Choose one meaningful task and give it your attention for ten minutes.","Reconnect with purpose"))
    return out[:2]


def hero(title,subtitle):
    st.markdown(f'<div class="cf-hero"><div class="cf-eyebrow">CoreFlow · a calmer way forward</div><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)


def nav():
    options=["Home","Check in","My Zones","Reset & practice","Open loops","Insights","Reflect","Knowledge","Feedback"]
    st.radio("Explore",options,key="page",horizontal=True,label_visibility="collapsed")


def login():
    if not configured:
        st.info("**Preview mode:** Your entries are temporary and disappear when the Streamlit session ends. Configure Supabase to enable accounts and permanent cloud sync.")
        return
    if user():
        with st.sidebar:
            st.success("Private account connected")
            st.caption(st.session_state.auth.get("email",""))
            if st.button("Refresh my data"):sync();st.rerun()
            if st.button("Sign out"):
                try:client().auth.sign_out()
                except Exception:pass
                st.session_state.auth=None;st.session_state.records=[];st.rerun()
        return
    st.markdown("### Save your progress across devices")
    st.caption("Use an email one-time code. Your reflections stay private to your account.")
    with st.form("login_email"):
        email=st.text_input("Email address",placeholder="you@example.com")
        submit=st.form_submit_button("Send sign-in code",type="primary")
    if submit:
        if "@" not in email:st.warning("Enter a valid email.")
        else:
            try:
                client().auth.sign_in_with_otp({"email":email,"options":{"should_create_user":True}})
                st.session_state.pending_email=email;st.success("Check your inbox for the sign-in code. If you receive a link instead, configure the Supabase email template to include {{ .Token }}.")
            except Exception:st.error("Could not send the code. Check the email provider settings or try again.")
    if st.session_state.pending_email:
        with st.form("otp"):
            code=st.text_input("Six-digit email code",max_chars=8)
            verify=st.form_submit_button("Verify and continue")
        if verify:
            try:
                res=client().auth.verify_otp({"email":st.session_state.pending_email,"token":code.strip(),"type":"email"})
                if not res.user:raise ValueError("No user")
                st.session_state.auth={"id":str(res.user.id),"email":res.user.email}
                sync();st.rerun()
            except Exception:st.error("Invalid or expired code. Request a new code.")
    st.stop()


def home():
    hero("Make room for what matters.","Understand your energy. Notice your patterns. Take one kind, useful step.")
    cs=rows("checkin")
    if not cs:
        st.markdown("### Start with one honest moment")
        st.write("No scores to chase. No perfect days required. Take 45 seconds to notice how you are and get a small next step.")
        if st.button("🌱 Begin my first check-in",type="primary",use_container_width=True):st.session_state.page="Check in";st.rerun()
    else:
        c=cs[-1]["payload"]
        a,b,d=st.columns(3)
        a.metric("Your latest reflection",f'{index(c)}/100',help="Unvalidated self-reflection index, not a medical measurement")
        b.metric("Energy now",f'{c["energy"]}/10')
        d.metric("Moments noticed",len(cs))
        st.markdown("### A helpful next step")
        for title,why,practice in suggestions(c):
            st.markdown(f'<div class="cf-card"><h3>{title}</h3><p>{why}</p><span class="cf-caption">Try: {practice}</span></div>',unsafe_allow_html=True)
        if st.button("Check in again",type="primary"):st.session_state.page="Check in";st.rerun()
    st.markdown('<div class="cf-quote">“The goal is not to have maximum energy all the time. It is to understand your needs and choose a meaningful next action.”</div>',unsafe_allow_html=True)
    st.caption("CoreFlow is a personal wellbeing experiment, not a diagnosis. The Conscious Energy framework is exploratory.")


def checkin():
    hero("How are you, really?","Pause for a moment. There is no right answer.")
    with st.form("checkin",clear_on_submit=True):
        energy=st.slider("How much energy do you feel?",0,10,5,help="0 = exhausted, 10 = full of energy")
        demand=st.slider("How strongly do you feel a need for something more?",0,10,5)
        uncertainty=st.slider("How much uncertainty is on your mind?",0,10,4)
        zone=st.selectbox("Which part of life is most active right now?",ZONES)
        emotion=st.selectbox("Which feeling fits best?",EMOTIONS)
        mode=st.radio("What is guiding you?",["Values-connected","Mixed","Reactive / externally driven"],horizontal=True)
        signs=st.multiselect("Any signs of overload?",["Frustrated","Hard to focus","Seeking quick relief","Restless","Mentally tired","Self-critical"])
        note=st.text_area("What is behind this feeling? (optional)",max_chars=500)
        submitted=st.form_submit_button("Save my reflection",type="primary",use_container_width=True)
    if submitted:
        c=dict(energy=energy,demand=demand,uncertainty=uncertainty,zone=zone,emotion=emotion,mode=mode,signs=signs,note=note)
        if add("checkin",c):
            st.success("Saved. You took a moment to understand yourself.")
            st.metric("Reflection index (experimental)",f"{index(c)}/100")
            for title,why,p in suggestions(c):st.info(f"**{title}** · {why} Try **{p}**.")
            st.caption("This number is a heuristic. A low score is not a failure; a high score is not a diagnosis.")


def zones():
    hero("Your life has many Zones.","Make space for the ones that restore you, not only the ones that demand your time.")
    cs=rows("checkin")
    if cs:
        df=pd.DataFrame([{**r["payload"],"score":index(r["payload"])} for r in cs])
        z=df.groupby("zone").agg(average_energy=("energy","mean"),moments=("energy","count")).reset_index()
        st.bar_chart(z.set_index("zone")["average_energy"],color="#4D8A79",horizontal=True)
        st.caption("Average reported energy while each Zone was active. These are associations, not proof of cause.")
    else:st.info("Check in a few times to see which Zones tend to coincide with more energy.")
    with st.form("zone_note"):
        z=st.selectbox("Choose a Zone to nurture",ZONES)
        value=st.text_input("What makes this Zone meaningful to you?",max_chars=200)
        step=st.text_input("One small action you can take",max_chars=200)
        if st.form_submit_button("Save my intention",type="primary"):
            if step.strip():add("zone",{"zone":z,"value":value,"step":step});st.success("Your intention is saved.")
            else:st.warning("Write one small action.")
    for r in reversed(rows("zone")[-8:]):
        p=r["payload"];st.markdown(f'**{p["zone"]}** · {p["step"]}');st.caption(p.get("value",""))


def practice():
    hero("A small reset can change your next hour.","Pick what you need. Two minutes is enough to begin.")
    name=st.selectbox("Choose a practice",list(PRACTICES))
    with st.container(border=True):
        for i,s in enumerate(PRACTICES[name],1):st.markdown(f"**{i}.** {s}")
    st.caption("Slow breathing may not suit everyone. If you feel dizzy or uncomfortable, stop and breathe normally.")
    with st.form("practice"):
        before=st.slider("Energy before",0,10,5)
        after=st.slider("Energy after",0,10,5)
        note=st.text_input("What changed? (optional)",max_chars=250)
        if st.form_submit_button("Save practice reflection",type="primary"):
            if add("practice",{"practice":name,"before":before,"after":after,"note":note}):
                st.success("Saved. Noticing what works for you is the progress.")


def loops():
    hero("Give your mind fewer open tabs.","Write it down, choose a next step, then let yourself pause.")
    with st.form("loop"):
        title=st.text_input("What's unfinished?",max_chars=140)
        step=st.text_input("The smallest next step",max_chars=200)
        if st.form_submit_button("Get it out of my head",type="primary"):
            if title.strip():add("loop",{"title":title.strip(),"step":step,"closed":False});st.success("Captured. You don't have to keep rehearsing it.")
            else:st.warning("Give the task a name.")
    for r in reversed(rows("loop")):
        p=r["payload"]
        with st.container(border=True):
            st.write("✅" if p.get("closed") else "◻️",p["title"])
            if p.get("step"):st.caption("Next: "+p["step"])
            if not p.get("closed") and st.button("Mark complete",key="done"+r["id"]):
                if user():
                    try:client().table("coreflow_records").update({"payload":{**p,"closed":True}}).eq("id",r["id"]).execute();sync()
                    except Exception:st.error("Could not update this task.")
                else:p["closed"]=True
                st.rerun()


def insights():
    hero("Notice patterns, not perfection.","Your story is more useful than any single score.")
    cs=rows("checkin")
    if len(cs)<2:st.info("After two or more check-ins, your trends will appear here.");return
    data=[]
    for r in cs:
        p=r["payload"]
        data.append({"date":pd.to_datetime(p.get("recorded_at",r.get("created_at")),utc=True),"energy":p["energy"],"demand":p["demand"],"index":index(p),"zone":p["zone"],"emotion":p["emotion"]})
    df=pd.DataFrame(data).sort_values("date")
    a,b,c=st.columns(3)
    a.metric("Average energy",f'{df.energy.mean():.1f}/10')
    b.metric("Average demand",f'{df.demand.mean():.1f}/10')
    c.metric("Reflections",len(df))
    fig=px.line(df,x="date",y=["energy","demand"],markers=True,color_discrete_sequence=["#377c6b","#e2a66b"],labels={"value":"Self-rating (0–10)","date":"Date","variable":"Measure"})
    fig.update_layout(margin=dict(l=5,r=5,t=10,b=5),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=300)
    st.plotly_chart(fig,use_container_width=True)
    st.subheader("What tends to support you?")
    z=df.groupby("zone").agg(avg_energy=("energy","mean"),n=("energy","count")).sort_values("avg_energy",ascending=False)
    st.dataframe(z.rename(columns={"avg_energy":"Average energy","n":"Check-ins"}),use_container_width=True)
    ps=rows("practice")
    if ps:
        pf=pd.DataFrame([{"practice":r["payload"]["practice"],"change":r["payload"]["after"]-r["payload"]["before"]} for r in ps])
        st.subheader("Which practices help?")
        st.dataframe(pf.groupby("practice").agg(avg_change=("change","mean"),sessions=("change","count")),use_container_width=True)
    st.caption("Small samples, self-reporting and expectations can distort these patterns. Correlation is not causation.")
    st.download_button("Download my check-ins (CSV)",df.to_csv(index=False),"coreflow_checkins.csv","text/csv")


def reflect():
    hero("Turn experiences into insight.","Your research grows stronger when you record both supporting and contradictory evidence.")
    with st.form("reflect"):
        typ=st.selectbox("Entry type",["Observation","Hypothesis","Evidence for","Evidence against","Question"])
        topic=st.selectbox("Related concept",[x[0] for x in THEORY])
        text=st.text_area("What did you notice or learn?",max_chars=2000)
        if st.form_submit_button("Save reflection",type="primary"):
            if text.strip():add("journal",{"type":typ,"topic":topic,"text":text});st.success("Added to your research journal.")
            else:st.warning("Write a reflection first.")
    for r in reversed(rows("journal")[-25:]):
        p=r["payload"]
        with st.expander(f'{p["type"]} · {p["topic"]}'):
            st.write(p["text"])


def knowledge():
    hero("The ideas behind CoreFlow.","Explore the framework while keeping hypotheses separate from established science.")
    q=st.text_input("Search concepts",placeholder="Try Core, saturation, open loops…")
    for title,description,status in THEORY:
        if q.lower() not in (title+description).lower():continue
        with st.expander(f"{title} · {status}",expanded=bool(q)):
            st.write(description)
    st.info("**Scientific integrity:** 'Conscious Energy' is a proposed philosophical model, not a recognised physical quantity. The app's numerical index is unvalidated. Its practical exercises can be evaluated independently of the theory.")


def feedback():
    hero("Help shape something genuinely useful.","Tell us what helped, what felt confusing, and what you'd change.")
    with st.form("feedback",clear_on_submit=True):
        rating=st.feedback("stars")
        helped=st.text_area("What gave you value today?",max_chars=1000)
        friction=st.text_area("What felt confusing, unnecessary or frustrating?",max_chars=1000)
        idea=st.text_area("What would make you want to return tomorrow?",max_chars=1000)
        ok=st.checkbox("I agree to share this feedback with the app creator for product research.")
        send=st.form_submit_button("Send feedback",type="primary")
    if send:
        if rating is None:st.warning("Choose a rating first.")
        elif not ok:st.warning("Please consent before sending feedback.")
        elif user():
            try:
                client().table("coreflow_feedback").insert({"user_id":user(),"rating":rating+1,"helpful":helped,"friction":friction,"suggestion":idea}).execute()
                st.success("Thank you. Your feedback was submitted privately.")
            except Exception:st.error("Feedback could not be submitted. Please try again.")
        else:st.warning("Cloud feedback requires sign-in. Configure Supabase and sign in to send feedback.")
    st.caption("Feedback is visible only to the project owner via the Supabase dashboard. Please avoid including sensitive health details.")

login()
nav()
{"Home":home,"Check in":checkin,"My Zones":zones,"Reset & practice":practice,"Open loops":loops,"Insights":insights,"Reflect":reflect,"Knowledge":knowledge,"Feedback":feedback}[st.session_state.page]()
st.divider()
st.caption("🌿 CoreFlow beta · An experimental self-reflection tool, not medical advice or a measure of consciousness. Seek qualified support for persistent distress.")
