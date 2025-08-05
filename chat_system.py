import streamlit as st
from datetime import datetime
import json
import os
import uuid
import time
import openai 

def get_chat_store():
     """Get the chat storage"""
     if os.path.exists("chat_store.json"):
          with open("chat_store.json","r") as f:
               return json.load(f)
     return {"rooms":{}}

def save_chat_store(store):
     """Save the chat storage"""
     with open("chat_store.json","w") as f:
          json.dump(store, f)
          

def create_chat_room(case_id,creator_name,case_description):
     """Create a new chat room for a case"""
     store=get_chat_store()

     if case_id not in store["rooms"]:
          room_data={ 
               "id":case_id,
               "created_at": datetime.now().isoformat(),
               "creator": creator_name,
               "description": case_description,
               "participants": [creator_name,"Dr.AI Assistant","Dr.sahej","Dr.nikhil"],
               "messages":[]
          }

          welcome_message=            {
               "id": str(uuid.uuid4()),
               "user":"Dr.AI Assistant",
               "content": f"Welcome to the case discussion for'{case_description}'. I ahev analysed the image and i am here to assist you . feel free to ask me specific questions about the findings.",
               "type": "text",
               "timestamp": datetime.now().isoformat()
            }
          room_data["messages"].append(welcome_message)

          store["rooms"][case_id]=room_data
          save_chat_store(store)

     return case_id
    

def join_chat_room(case_id,user_name):
     """join an existing chat room"""
     store=get_chat_store()

     if case_id in store["rooms"]:
          if user_name not in store["rooms"][case_id]["participants"]:
               store["rooms"][case_id]["participants"].append(user_name)
               save_chat_store(store)
          return True
     return False

def add_message(case_id,user_name,message,message_type="text"):
     """Add a message to chat room """
     store=get_chat_store()

     if case_id not in store["rooms"]:
          message_data=            {
               "id": str(uuid.uuid4()),
               "user":user_name,
               "content": message,
               "type": message_type,
               "timestamp": datetime.now().isoformat()
            }
          

          store["rooms"][case_id]["messages"].append(message_data)
          save_chat_store(store)
          return message_data

     return None

def get_messages(case_id,limit=50):
     """Get the most recent messages from a chat room """
     store=get_chat_store()

     if case_id in store["rooms"]:
          messages=store["rooms"][case_id]["messages"]
          return messages[-limit:] if len(messages)> limit else messages
     return []


def get_available_rooms():
     """Get a list of avaialable chat rooms"""
     store=get_chat_store()
     rooms=[]

     for room_id ,room_data in store["rooms"].items():
          room.append({
               "id":room_id,
               "description":room_data["description"],
               "creator": room_data["creator"],
               "created_at": room_data["created_at"],
               "participants": len(room_data["participants"])
          })

     rooms.sort(key=lambda x:x["created_at"],reverse=True)
     return rooms

def get_openai_response(user_question,case_description,findings=None,api_key=None):
     """Get a response from Open AI based on medical context and user question"""
     if not api_key:
          return "Please configure your open AI key in the sidebar to get AI response"
     
     client=openai.OpenAI(api_key=api_key)

     finding_text=""
     if findings and len(findings)>0:
          finding_text="the key findings in the image are: \n"
          for i,finding in enumerate(findings,1):
               finding_text +=f"{i}.{finding}\n"
     

     system_prompt=f""" you are DR. AI assistant, a medical specialist analyzing a medical image.The image is from a case described as "{case_description}".
     {finding_text}.andPlease provide an expert , accurate and helpful response to the doctor's question.save_chat_storeBase your response on the findings and your medical expertise.
     Respond as if you are speaking directly to the doctor in a collaborative setting.Keep your response concise but informative, focusing on the relevant medical details."""

     try:
          response= client.chat.completions.create(
               model="gpt-3.5-turbo",
               messages=[
                    {"role": "system","content":system_prompt},
                    {"role":"user","content":user_question}
               ],
               max_tokens=300,
               temperature=0.2
          )

          return response.choices[0].message.content
     
     except Exception as e:
          print(f"Error with OpenAI API:{e}")
          return f"i apologize,but i encountered an error while anlyzing your question.Please try again or rephrase your question. Error details:{str(e)}"
     

def render_chat_interface():
     """Render the chat interface in the Streamlit app"""
     st.subheader("Multi-Doctor collaboration")

     if "user_name" not in st.session_state:
          st.session_state.user_name="Dr.Anonymous"

     user_name=st.text_input("Your Name", value=st.session_state.user_name)
     if user_name != st.session_state.user_name:
          st.session_state.user_name=user_name

     tab1, tab2=st.tabs(["Join Existing Case","Create new case"])
     
     with tab1:
          rooms=get_available_rooms()
          if rooms:
               room_options={f"{room['id']}-{room['description']} (by{room['creator']})": room["id"] for room in rooms }
               selected_room=st.selectbox("Select Case",option=list(room_options.keys()))

               if st.button("Join Discussion"):
                    selected_case_id=room_options[selected_room]
                    if join_chat_room(selected_case_id,user_name):
                         st.session_state.current_case_id=selected_case_id
                         st.rerun()
               
               else:
                    st.info("No active case discussion.Create a new one!")
     
     with tab2:

          case_description=st.text_input("Case Description")

          can_create_discussion="file_data" in st.session_state and "file_type"  in st.session_state and st.session_state.file_type is not None

          if can_create_discussion:
               case_id=f"{st.session_state.file_type.upper()}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
          
          if st.button("Create discussion"):
               if case_description:
                    created_case_id=create_chat_room(case_id,user_name,case_description)
                    st.session_state.cuurent_case_id=created_case_id
                    st.rerun()

               else:
                    st.error("please provide a case description")
          
          else:
               if "file_data" not in st.session_state:
                    st.info("upload and image first to create a new case discussion")
               elif "file_type" not in st.session_state or st.session_state.file_type is None:
                    st.info("Please complete the image upload and processing beforee creating a discussion")
               else:
                    st.info("upload and image first to create a new case discussion")
     
     if "current_case_id" in st.session_state:
          case_id=st.session_state.current_case_id
          store=get_chat_store()

          if case_id in store["rooms"]:
               room_data =store["rooms"][case_id]

               st.subheader(f"case discussion:{room_data['description']}")
               st.caption(f"created by{room_data['creator']}.{len(room_data['participants'])}participants")

               response_col1,response_col=st.columns(2)
               with response_col1:
                    get_ai_response=st.checkbox("Get AI Assisteant Response",value=True)
               with response_col2:
                    if get_ai_response:
                         doctor_response=False

                    else:
                         doctor_response=st.checkbox("Get Doctor Response",value=True)
                         if doctor_response:
                              doctor_name=st.selectbox("Select Doctor",["Dr.Jphnson","Dr.sahej","Dr.patel"])


          messages=get_messages(case_id)

          chat_container=st.container()
          with chat_container():
                    for msg in messages:
                         with st.chat_message(name=msg["user"],avatar=":)" if msg["user"]!= user_name else ":)"):
                              if msg["type"]=="text":
                                   st.write(msg["content"])
                              elif msg["type"]== "annotation":
                                   st.write("**Image annotation:**")
                                   st.write(msg["content"])

          message=st.chat_input("Type your message here")
          if message:
               add_message(case_id,user_name,message)

               if get_ai_response:
                    with st.spinner("AI assistant is analysing...."):
                         time.sleep(1)

                    findings=st.session_state.get("findings",None)

                    api_key=st.session_state.get("OPENAI_API_KEY",None)
                    ai_response=get_openai_response(message,room_data["description"],findings,api_key)
                    add_message(case_id,"Dr.AI Assistant",ai_response)
               elif doctor_response:
                    with st.spinner(f"{doctor_name}is typing...."):
                         time.sleep(1)
                    doctor_response={ "Dr.Johnson":"From a cardiac perspective , I'd want to rule out any cardiac involvement.The mid cardiomegaly neted in the image warrants further cardiac workup,possibly an ecg",
                                     "Dr.sahej": "These infiltrates have a distribution pattern typical of atypical pneumonia. I'd recommend a sputum culture and respiratory pathogen panel to"}
                    doc_response=doctor_response.get(doctor_name,"I concur with the assessment.let's monitor the patient response to treatment")
                    add_message(case_id,doctor_name,doc_response)
               
               st.rerun()

          with st.expander("Add Image Annotation"):
               annotation=st.text_area("Describe what you see in the image")
               if st.button("Submit Annotation"):
                    add_message(case_id,user_name,annotation,message_type="annotation")
                    st.rerun()    

     else:
          st.error("This case discussion no longer exists")
          if st.button("Return to room selection"):
               del st.session_state.current_case_id
               st.rerun()

def create_manual_chat_room(creator_name,case_description):
     """Create a chat room without file upload"""

     case_id=f"CASE-{datetime.now().strftime('%Y%m%d%H%M%S')}"
     return create_chat_room(case_id,creator_name, case_description)