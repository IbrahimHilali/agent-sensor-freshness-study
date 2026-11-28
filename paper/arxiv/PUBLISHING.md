# How to publish the MSP paper

## Before submitting
1. **Make the repositories public** (or archive a snapshot on Zenodo to get a DOI). The paper's availability section points to both GitHub repositories; reviewers and readers must be able to open them.
2. **Pick a licence** for the code. The paper currently says none has been chosen.
3. **Add your affiliation and an e-mail address** on the title page if you have one. "Independent research" is accepted by arXiv and most venues.
4. **Keep the AI-use statement.** arXiv and almost all venues (IEEE, ACM, USENIX, Springer) require authors to disclose substantial use of AI tools and do not allow an AI as an author. You are responsible for every claim and citation, so read the paper once end to end.

## Step 1: arXiv preprint
1. Create an account at https://arxiv.org/user/register using an institutional e-mail if you have one; this can make endorsement automatic.
2. Primary category: **cs.CR** (Cryptography and Security). Cross-list to **cs.RO** (Robotics) and **cs.NI** (Networking and Internet Architecture).
3. First-time submitters to a category usually need an **endorsement**. When you start the submission arXiv gives you an endorsement code; send it to someone who has published several papers in cs.CR or cs.RO (for example a co-author, former professor or a researcher whose work you cite) and ask them to endorse you at https://arxiv.org/auth/endorse.
4. Upload `msp-paper.tex` and the `figures/` folder (zip or tar them together; arXiv compiles it). Licence: CC BY 4.0 is the usual choice if you want maximum reuse.
5. Submissions announce the next weekday after the daily cut-off (14:00 US Eastern). You get a permanent ID such as `arXiv:2612.xxxxx`.

## Step 2: peer-reviewed venue
The paper is an experience report with first measurements and no comparative evaluation yet. That fits workshops and practice/experience tracks now, and a main-track paper once the ROS 2/DDS, Zenoh and MQTT comparison and hardware tests are done.

Good fits now (check each call for papers for current dates and formatting; most need a conversion to their template, e.g. IEEEtran or ACM acmart):
- **ACM CCS workshops** such as CPSIoTSec (security of cyber-physical systems and IoT).
- **IEEE Security & Privacy workshops** (SPW), several of which cover AI/agent or CPS security.
- **NDSS workshops**, e.g. AutoSec (automotive and autonomous vehicle security).
- **IEEE/RSJ IROS** or **ICRA** workshops on robot security, safety or software engineering.
- **ROSCon** (talk, not a paper) for the ROS 2 bridge findings.

After the comparative evaluation (main tracks):
- Security: USENIX Security, ACM CCS, IEEE S&P (Oakland), NDSS, ACSAC, RAID.
- Robotics/systems: IEEE ICRA, IROS, IEEE Robotics and Automation Letters (RA-L), ACM/IEEE ICCPS.
- Journals: ACM Transactions on Cyber-Physical Systems, IEEE Transactions on Dependable and Secure Computing.

## Strengthening the paper before a main track
- Fair benchmark vs ROS 2/DDS, Zenoh, MQTT with matched QoS and security, cold start and steady state separately.
- ARM64, concurrency and lossy-link runs.
- The 13-item hardware safety checklist on a real actuator.
- The independent security review (scoping package is ready in `docs/security/`).
