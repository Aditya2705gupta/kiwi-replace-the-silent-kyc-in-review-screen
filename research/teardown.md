# Kiwi card application and KYC: the journey, from public sources

**Method.** Aditya isn't eligible for a Kiwi card (it needs an income above ₹3 lakh a year [G1]), so he could not
open an account. So this walk-through is rebuilt from public sources instead of his phone: Kiwi's own help centre,
a step-by-step application guide, and public user reports. Every row cites its source. There are **no app
screenshots**: the deck redraws the journey as a neutral diagram, with no Kiwi images or branding.
Seconds are estimates, labelled as such. Researched 2026-12-07.

Sources:
- [K1] Kiwi help centre, "How do I track my application?": https://gokiwi.in/helpcenter/cardapplication/4c1/
- [K2] Kiwi help centre, "How long does approval take?": https://gokiwi.in/helpcenter/cardapplication/4c2/
- [K3] Kiwi help centre, "What is Video KYC and what do I need for it?": https://gokiwi.in/helpcenter/cardapplication/4b1/
- [K4] Kiwi help centre, "My Video KYC will not start or keeps failing": https://gokiwi.in/helpcenter/cardapplication/4b2/
- [K5] Kiwi help centre, "Why was my application rejected?": https://gokiwi.in/helpcenter/cardapplication/4c3/
- [K6] Kiwi help centre, Card application & KYC index (article list): https://gokiwi.in/helpcenter/cardapplication/
- [G1] Building Dhan, "KIWI RuPay Credit Card Review" (18 Nov 2026), step-by-step application: https://buildingdhan.in/kiwi-rupay-credit-card-review/
- [R1] r/CreditCardsIndia, "It's been 14 days since my kiwi card is under process" (title and search excerpt only; the page could not be fetched): https://www.reddit.com/r/CreditCardsIndia/comments/1s0qh1w/its_been_14_days_since_my_kiwi_card_is_under/
- [R2] r/CreditCardsIndia, "Kiwi Card Issue After Video Kyc" (search excerpt only): https://www.reddit.com/r/CreditCardsIndia/comments/15zz1kp/kiwi_card_issue_after_video_kyc/
- [F1] Kiwi's Facebook page, WhatsApp template post "Your updated Credit Card application details are available in the Kiwi app … Please review the details and continue.": https://www.facebook.com/kiwiappindia/posts/credit-card-application-update-hi-1your-updated-credit-card-application-details-/941493655685631/
- RESEARCH.md (Muse): App Store and Play Store review quotes and complaint themes.

## The journey

| Step | Screen (described, no screenshot) | Taps (est.) | Seconds (est.) | What slowed or confused a customer here |
|---|---|---|---|---|
| 1. Sign up | Mobile number + OTP [G1] | 3 | 30 | Nothing notable. |
| 2. Verify PAN | PAN entry [G1] | 2 | 30 | Details must match PAN and Aadhaar exactly; a mismatch is a listed rejection cause [G1]. |
| 3. Application form | Personal, career and address details; salaried applicants give different home and office addresses [G1] | 15–25 | 300 | Long form; the guide advises "about 30 minutes, so you can finish in one sitting" [G1]. |
| 4. Video KYC | A live video call with a bank agent; needs the original PAN card, camera, mic, location on. 7:30 AM–11 PM, no booking [K3] | 5 | 300–900 | Waits for an agent ("busiest in the evening"), dropped calls, GPS errors, app freezes [K4]. |
| 5. Waiting for the bank | Status shown on the app home screen; Kiwi's help says this is *all* the tracking there is [K1] | 1 per check | — | Approval "usually takes 7 to 10 working days after Video KYC … can take longer" [K2]. Users report "KYC in review" for 14 days to a month [R1, R2, RESEARCH.md]. |
| 6a. Approved | Card appears in the app; WhatsApp and email message [K2] | — | — | — |
| 6b. Rejected | Reason shown in the app [K5] | — | — | Users with a 730+ CIBIL score rejected without understanding why (RESEARCH.md). |
| 6c. More details needed | WhatsApp: "Your updated Credit Card application details are available in the Kiwi app … Please review the details and continue." [F1] | — | — | The customer has to open the app to learn what is needed. |
| 7. Activate | First payment of at least ₹100 from the app [G1] | 4 | 60 | — |

## Friction points

1. **Step 5, the wait with no timeline.** The only tracking is a status on the home screen [K1]. Kiwi's own
   help page gives 7–10 working days [K2], but users report 14+ days and a month on "KYC in review"
   [R1, R2; RESEARCH.md: "I have been waiting for the approval from last 1 month, but till date its showing
   your KYC is in review."]. They can't tell a normal wait from a stuck one, so they contact support.
2. **Step 5 → support load.** Slow support is the most frequent complaint theme in RESEARCH.md (~6 of ~20
   reviews), and one user calls Kiwi's WhatsApp support "a waste of time" while their KYC sits in review [R2].
   Some of those contacts are "where is my application?" questions a clearer status could answer.
3. **Step 4, Video KYC failures.** Kiwi's own help lists four failure modes and a fallback home visit that
   the user has to request through Need Help [K4]. The status gives no hint which one applies.
4. **Step 6b, rejection without a usable reason.** Rejections reach users with good scores (RESEARCH.md), and
   the help page only says the bank looks at "a number of factors" [K5].

## What Kiwi does well

- The help centre is clear and specific: requirements, hours, failure fixes and a stated 7–10 day timeline [K2–K4].
- Approval is pushed by WhatsApp and email, not only in the app [K2].
- A home-visit fallback exists when Video KYC keeps failing [K4].

## Limits of this walk-through

Built from public sources, not a live account: the exact wording and layout of Kiwi's status screen are not
observed, step times are estimates, and the Reddit reports are read from search excerpts only.

Personal details removed: yes
