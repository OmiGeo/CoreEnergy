# CoreFlow Cloud Beta

A mobile-friendly Streamlit wellbeing experiment based on the practical part of the Conscious Energy / Core–Zone framework. Designed for small, opt-in user testing.

## Deploy (about 15–30 minutes once you have accounts)

1. Create a **private GitHub repository** and upload `streamlit_app.py`, `requirements.txt`, `.streamlit/config.toml`, `schema.sql`, `.gitignore` and this README. Do **not** upload passwords or keys.
2. Create a [Supabase](https://supabase.com/dashboard) project. In **SQL Editor**, run `schema.sql`. The schema creates user-scoped records and private feedback with Row Level Security.
3. In **Authentication → Providers → Email**, enable email OTP. For a six-digit code flow, set the email template to show `{{ .Token }}` (not only `{{ .ConfirmationURL }}`). Set up an SMTP provider for a real public beta; default email delivery is rate-limited. Test sign-in on a phone and laptop using the same email.
4. Copy **Project URL** and **publishable/anon key** from Supabase project settings. Use the public anon key, **never** the service-role key. If Supabase presents a new `sb_publishable_...` key, it can be used as the client key.
5. Open [Streamlit Community Cloud](https://share.streamlit.io/), sign in with GitHub, choose **Create app**, repository and `streamlit_app.py` as the entrypoint.
6. In **Advanced settings → Secrets**, enter the following with your actual values:

   ```toml
   SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
   SUPABASE_ANON_KEY = "YOUR_PUBLIC_ANON_OR_PUBLISHABLE_KEY"
   ```

7. Deploy. Share the generated `*.streamlit.app` URL with testers. **No URL is created by this ZIP itself.**
8. View feedback in **Supabase → Table Editor → coreflow_feedback**. Do not publish this table or use a service-role key in the app.

### Preview locally (without Supabase)

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Without secrets, **preview mode** runs using temporary Streamlit session state only. It is not cross-device or persistent. Cloud testing should use Supabase so data survives app restarts and each user has isolated records.

## What testers get

- A welcoming, mobile-responsive home screen, a clear first action and gentle language.
- A 45-second energy/demand/uncertainty check-in and a concrete next step.
- Zones for work, relationships, health, creativity and rest; reflective intentions.
- Five short practices, open-loop capture, journal, trends and CSV export.
- A simple feedback form that sends ratings and suggestions to the project owner.
- Email OTP account for cross-device data sync; per-user database permissions.

## Research integrity

The 0–100 reflection index is **not a scientifically validated measurement**. The underlying Conscious Energy theory is exploratory. Avoid marketing it as treatment, a medical diagnosis, or proof of a physical energy field. Assess actual benefit with a short pre/post question and a 7-day follow-up, plus usability feedback.

## Pilot suggestion

Invite **10–20 consenting adults** for **7–14 days**. Ask three questions at start and end: (1) How well can you identify your current needs? (0–10); (2) How often do you take a helpful action when overwhelmed? (0–10); (3) Was CoreFlow useful this week? (0–10). Measure voluntary retention, completed practices and written feedback. Do not use scores to evaluate individuals or make clinical claims.

## Privacy / operational notes

- All personal reflections are stored in Supabase, not only on the phone. Tell testers this before sign-up and get informed consent.
- Enable appropriate email security and Supabase backups; set a data-retention policy before inviting real users.
- Each person can download check-ins as CSV. **Full account deletion and all-data export are not yet implemented**; fulfil deletion requests manually in Supabase during the pilot, or implement self-service deletion before public launch.
- If the service grows beyond a small research pilot, obtain a privacy/legal review appropriate to users' jurisdictions and strengthen authentication/session handling, monitoring and abuse controls.
- Do not share health reflections publicly or build leaderboards from them.
- Supabase default email sending may not support many testers; configure custom SMTP and test OTP delivery.
