import streamlit as st
import time

from report_qa_chat import ReportQASystem,ReprotQAChat

def render_qa_chat_interface():
    """Render QA Chat interface in Streamlit"""
    st.subheader("Medical Report QA System")

    if "qa_system" not in st.session_state:
        api_key=st.session_state.get("OPENAI_API_KEY",st.session_state.get("openai_key",None))
        st.session_state.qa_system=ReportQASystem(api_key=api_key)

    if "qa_chat" not in st.session_state:
        st.session_state.qa_chat=ReprotQAChat()

    if "qa_user_name" not in st.session_state:
        st.session_state.qa_user_name="Dr.User"

    user_name=st.text_input("Your name",value=st.session_state.qa_user_name,key="qa_name_input")

    if user_name!=st.session_state.qa_user_name:
        st.session_state.qa_user_name=user_name

    qa_tab1,qa_tab2=st.tabs(["Join Existing Q&A","create the new Q&A Room"])

    with qa_tab1:

        qa_room=st.session_state.qa_chat.get_qa_rooms()
        if qa_room:
            room_options={f"{room['name']}(by{room['creator']})":room["id"]
                         for room in qa_room}
            selected_room=st.selectbox("Select Q&A Room",options=list(room_options.keys()),key="qa_room_selsct")

            if st.button("Join Q&A Room",key="join_qa_btn"):
                selected_qa_id=room_options[selected_room]
                st.session_state.current_qa_id=selected_qa_id
                st.rerun()
            else:
                st.info("No active Q&Arooms.Create a new one!")
    
    with qa_tab2:
        room_name=st.text_input("Q&A Room Name",key="aq_room_name_input")
        if st.button("Create Q&A Room",key="create_qa_btn"):
            if room_name:
                created_qa_id=st.session_state.qa_chat.create_qa_room(user_name,room_name)
                st.session_state.current_qa_id=created_qa_id
                st.rerun()
            
            else:
                st.error("Please provide a rooom name")

    if "current_qa_id" in st.session_state:
        qa_id=st.session_state.current_qa_id
        qa_room=st.session_state.qa_chat.get_qa_rooms()

        current_room=None
        for room in qa_room:
            if room["id"]==qa_id:
                current_room=room
                break
        
        if current_room:
            st.subheader(f"Q&A Room: {current_room['name']}")
            st.caption(f"Created by{current_room['creator']} on {current_room['created_at'][:10]}")
            
            if st.button("Clear Conversation History",key="clear_qa_hist"):
                st.session_state.qa_system.clear_history()
                st.info("Conversation history has been cleared")

            messages=st.session_state.qa_chat.get_messages(qa_id)
            qa_chat_container=st.container()
            with qa_chat_container:
                for msg in messages:
                    is_ai=msg["user"]=="Report AQ System"
                    with st.chat_message(name=msg["user"], avatar="assistant" if is_ai else "user"):
                        st.write(msg["content"])
            qa_message=st.chat_input("Ask a question about your medaicalreports",key="qa_msg_input")
            if qa_message:
                st.session_state.qa_chat.add_message(qa_id,user_name,qa_message)

                api_key=st.session_state.get("OPENAI_API_KEY",st.session_state.get("openai_key",None))
                if api_key!=st.session_state.qa_system.api_key:
                    st.session_state.qa_system.api_key=api_key

                with st.spinner("ANalysing medical reports..."):
                    time.sleep(0.5)
                    ai_response=st.session_state.qa_system.answer_question(qa_message)
                
                st.session_state.qa_chat.add_message(qa_id,"Report QA System",ai_response)
                st.rerun()

            with st.expander("Room Settings"):
                if st.button("Delete QA Room ", key="del_qa_room"):
                   if st.session_state.qa_chat.delete_qa_room(qa_id):
                       st.success("Room Deleted successfully")
                       del st.session_state.current_qa_id
                       st.rerun()
                   else:
                       st.error("Failed to delete room")
        else:
             st.error("This Q&A room no longer exists")
             if st.button("Return to room selection",key="back_qa_btn"):
                 del st.session_state.current_qa_id
                 st.rerun()




