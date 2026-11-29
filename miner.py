import streamlit as st
import json
import os
import re

st.set_page_config(page_title="⛏️ History Miner")
st.title("⛏️ History Miner")

BASE_PROJECT_DIR = "Projects"
# Auto-detect project
projects = [d for d in os.listdir(BASE_PROJECT_DIR) if os.path.isdir(os.path.join(BASE_PROJECT_DIR, d))]
active_project = st.selectbox("Select Project:", projects)

if st.button("⛏️ DIG FOR DATA"):
    hist_path = os.path.join(BASE_PROJECT_DIR, active_project, "history.json")
    
    if not os.path.exists(hist_path):
        st.error("History file not found!")
        st.stop()
        
    with open(hist_path, "r", encoding="utf-8") as f:
        history = json.load(f)
    
    # We scan BACKWARDS from the end of time
    found = {}
    targets = [
        "MI_Master_Record", "MC_Frontier", "MI_Project_Status", 
        "MC_Blindspots", "SI_Observed_Profile", "SI_User_Profile"
    ]
    
    st.write(f"Scanning {len(history)} turns...")
    
    for msg in reversed(history):
        content = msg.get("content", "")
        
        # Look for JSON blocks (Harvest outputs)
        if "{" in content and "MI_Master_Record" in content:
            try:
                # Extract JSON
                json_match = re.search(r"\{.*\}", content, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group(0))
                    for k in targets:
                        # Only grab if we haven't found a newer version yet
                        if k not in found and k in data and data[k]:
                            found[k] = data[k]
                            st.success(f"✅ Recovered latest {k}")
            except: pass
            
    if found:
        st.subheader("💾 Saving Recovered Files...")
        for k, v in found.items():
            # Save as text files for safety
            safe_val = v
            if isinstance(v, (dict, list)): safe_val = json.dumps(v, indent=2)
            
            # Save to Recovered Folder
            rec_path = os.path.join(BASE_PROJECT_DIR, active_project, f"RECOVERED_{k}.txt")
            with open(rec_path, "w", encoding="utf-8") as f:
                f.write(str(safe_val))
            st.write(f"📄 Saved: `RECOVERED_{k}.txt`")
            
        st.balloons()
        st.success("DONE! Go to your project folder. Open the 'RECOVERED' text files and copy-paste them back into Gatewai.")
    else:
        st.warning("Could not automatically find JSON structures. You may need to read the history.json manually.")