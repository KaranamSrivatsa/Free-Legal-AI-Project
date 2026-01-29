import streamlit as st
from agno.agent import Agent
from agno.run.team import TeamRunOutput
from agno.team import Team
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.models.groq import Groq
from agno.knowledge.knowledge import Knowledge
from agno.vectordb.qdrant import Qdrant
from agno.knowledge.embedder.fastembed import FastEmbedEmbedder
from pypdf import PdfReader
import tempfile
import os

def extract_text_from_pdf(pdf_file):
    """Extract text from uploaded PDF file"""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(pdf_file.getvalue())
            tmp_path = tmp_file.name
        
        reader = PdfReader(tmp_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        
        os.unlink(tmp_path)
        return text.strip()
    except Exception as e:
        st.error(f"Error extracting PDF text: {e}")
        return None

def init_session_state():
    """Initialize session state variables"""
    if 'groq_api_key' not in st.session_state:
        st.session_state.groq_api_key = None
    if 'qdrant_url' not in st.session_state:
        st.session_state.qdrant_url = None
    if 'qdrant_api_key' not in st.session_state:
        st.session_state.qdrant_api_key = None
    if 'legal_team' not in st.session_state:
        st.session_state.legal_team = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'current_document' not in st.session_state:
        st.session_state.current_document = None
    if 'document_name' not in st.session_state:
        st.session_state.document_name = None
    if 'vector_db' not in st.session_state:
        st.session_state.vector_db = None
    if 'knowledge_base' not in st.session_state:
        st.session_state.knowledge_base = None

@st.cache_resource
def get_embedder():
    """Cache the embedder to avoid re-downloading/re-initializing models"""
    return FastEmbedEmbedder(id="BAAI/bge-small-en-v1.5", dimensions=384)

def main():
    st.set_page_config(page_title="Professional Free Legal AI", layout="wide")
    init_session_state()

    st.title("⚖️ Professional AI Legal Team (FREE)")
    st.success("✨ **Now Powered by Qdrant (Vector Memory) & Local FastEmbed (Free)**")

    with st.sidebar:
        st.header("🔑 API Configuration")
        
        # Groq Key
        groq_key = st.text_input(
            "Groq API Key (FREE)",
            type="password",
            value=st.session_state.groq_api_key if st.session_state.groq_api_key else "",
            help="Get free key from console.groq.com"
        )
        if groq_key:
            st.session_state.groq_api_key = groq_key
            os.environ['GROQ_API_KEY'] = groq_key

        st.divider()
        st.header("💾 Qdrant Configuration")
        st.info("💡 Use [Qdrant Cloud](https://cloud.qdrant.io) for a free perpetual database.")
        
        q_url = st.text_input("Qdrant Cluster URL", value=st.session_state.qdrant_url if st.session_state.qdrant_url else "", placeholder="https://xxx-yyy-zzz.qdrant.io")
        q_key = st.text_input("Qdrant API Key", type="password", value=st.session_state.qdrant_api_key if st.session_state.qdrant_api_key else "")
        
        if q_url and q_key:
            # Clean URL
            cleaned_url = q_url.strip().rstrip('/')
            st.session_state.qdrant_url = cleaned_url
            st.session_state.qdrant_api_key = q_key.strip()
            
            if st.button("🔌 Connect to Qdrant"):
                try:
                    with st.spinner("Initializing Local Embedder (Downloading model if first time)..."):
                        embedder = get_embedder()
                    
                    vector_db = Qdrant(
                        collection="free_legal_docs",
                        url=cleaned_url,
                        api_key=st.session_state.qdrant_api_key,
                        embedder=embedder
                    )
                    
                    st.session_state.vector_db = vector_db
                    st.success("✅ Connected to Qdrant successfully!")
                except Exception as e:
                    st.error(f"🔴 Connection Failed: {str(e)}")

        if st.session_state.groq_api_key and st.session_state.vector_db and not st.session_state.legal_team:
            st.divider()
            st.header("🤖 AI Model Selection")
            
            model_choice = st.selectbox(
                "Select Model",
                ["llama-3.1-8b-instant", "llama-3.3-70b-versatile"],
                help="8B-instant is faster and has more daily quota."
            )
            
            if st.button("🚀 Initialize Legal Team", type="primary"):
                with st.spinner("Initializing AI agents..."):
                    try:
                        model = Groq(id=model_choice)
                        
                        # Initialize knowledge base (num_documents limit is handled by the agent)
                        knowledge_base = Knowledge(vector_db=st.session_state.vector_db)
                        st.session_state.knowledge_base = knowledge_base

                        legal_researcher = Agent(
                            name="Legal Researcher",
                            role="Legal research specialist",
                            model=model,
                            tools=[DuckDuckGoTools()],
                            knowledge=knowledge_base,
                            # Disable automatic tool search to avoid Groq tool-calling errors
                            search_knowledge=False,
                            instructions=[
                                "Find legal cases relative to the document",
                                "Provide very concise research summaries (max 100 words)"
                            ],
                            markdown=True
                        )

                        contract_analyst = Agent(
                            name="Contract Analyst",
                            role="Contract analysis specialist",
                            model=model,
                            knowledge=knowledge_base,
                            search_knowledge=False,
                            instructions=[
                                "Identify key risks in the contract",
                                "Provide very concise analysis to save processing tokens"
                            ],
                            markdown=True
                        )

                        legal_strategist = Agent(
                            name="Legal Strategist", 
                            role="Legal strategy specialist",
                            model=model,
                            knowledge=knowledge_base,
                            search_knowledge=False,
                            instructions=[
                                "Provide actionable recommendations",
                                "Be extremely brief and direct"
                            ],
                            markdown=True
                        )

                        st.session_state.legal_team = Team(
                            name="Legal Team Lead",
                            model=model,
                            members=[legal_researcher, contract_analyst, legal_strategist],
                            knowledge=knowledge_base,
                            search_knowledge=False,
                            instructions=[
                                "Briefly summarize findings from the team",
                                "Ensure responses are under 250 words total"
                            ],
                            markdown=True
                        )
                        st.success(f"✅ Team Ready!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")

        if st.session_state.legal_team:
            st.divider()
            st.header("📄 Add to Knowledge Base")
            uploaded_file = st.file_uploader("Upload PDF to Memory", type=['pdf'])
            
            if uploaded_file:
                if st.button("📥 Store in Qdrant Memory"):
                    status_placeholder = st.empty()
                    try:
                        status_placeholder.info("⏳ Processing PDF...")
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            tmp_path = tmp_file.name
                        
                        status_placeholder.info("🚀 Creating embeddings (Vectorizing)... This may take 30-60s for large files.")
                        st.session_state.knowledge_base.add_content(path=tmp_path)
                        
                        st.session_state.document_name = uploaded_file.name
                        status_placeholder.success(f"✅ {uploaded_file.name} saved in Qdrant memory!")
                        os.unlink(tmp_path)
                    except Exception as e:
                        status_placeholder.error(f"Storage Error: {e}")
            
            st.divider()
            st.header("💡 Quick Actions")
            if st.button("🔄 Reset Chat"):
                st.session_state.chat_history = []
                st.rerun()

    # Main UI
    if not st.session_state.groq_api_key:
        st.info("👈 **Step 1**: Enter your FREE Groq API key in the sidebar.")
    elif not st.session_state.vector_db:
        st.info("👈 **Step 2**: Enter your Qdrant credentials and click 'Connect'.")
    elif not st.session_state.legal_team:
        st.info("👈 **Step 3**: Initialize the Legal Team.")
    else:
        st.header("💬 Legal Intelligence Chat")
        
        # Display chat history
        for msg in st.session_state.chat_history:
            if msg["role"] != "fast_analysis":
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
        
        # Process message-based analysis
        for i, msg in enumerate(st.session_state.chat_history):
            # ⚡ Fast Analysis
            if msg["role"] == "fast_analysis":
                with st.chat_message("assistant"):
                    with st.spinner("⚡ Analyzing memory..."):
                        try:
                            # MANUAL CONTEXT RETRIEVAL (Fixes Groq tool errors)
                            query = msg["content"]
                            context = ""
                            if st.session_state.knowledge_base:
                                results = st.session_state.knowledge_base.search(query=query, max_results=3)
                                if results:
                                    context = "CONTEXT FROM DOCUMENTS:\n" + "\n".join([r.content for r in results])
                            
                            enhanced_prompt = f"{context}\n\nQUESTION: {query}"
                            
                            agent = st.session_state.legal_team.members[1] # Analyst
                            response: TeamRunOutput = agent.run(enhanced_prompt)
                            if response.content:
                                st.markdown(response.content)
                                st.session_state.chat_history[i] = {"role": "assistant", "content": response.content}
                                st.rerun()
                        except Exception as e:
                            st.error(f"Analysis Error: {e}")
                            st.rerun()
            
            # 🤝 Full Team Analysis
            elif msg["role"] == "team_analysis":
                with st.chat_message("assistant"):
                    with st.spinner("🤝 Team Collaborating..."):
                        try:
                            # MANUAL CONTEXT RETRIEVAL
                            query = msg["content"]
                            context = ""
                            if st.session_state.knowledge_base:
                                results = st.session_state.knowledge_base.search(query=query, max_results=2)
                                if results:
                                    context = "CONTEXT FROM DOCUMENTS:\n" + "\n".join([r.content for r in results])
                            
                            enhanced_prompt = f"{context}\n\nUSER QUESTION: {query}"
                            
                            response: TeamRunOutput = st.session_state.legal_team.run(enhanced_prompt)
                            if response.content:
                                st.markdown(response.content)
                                st.session_state.chat_history[i] = {"role": "assistant", "content": response.content}
                                st.rerun()
                        except Exception as e:
                            st.error(f"Team Error: {e}")
                            st.rerun()

        # Quick Buttons
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📄 Contract Review"):
                st.session_state.chat_history.append({"role": "user", "content": "Analyze the contracts in your memory."})
                st.session_state.chat_history.append({"role": "fast_analysis", "content": "Review all documents in the knowledge base and provide a summary of legal obligations and risks."})
                st.rerun()
        with col2:
            if st.button("🔍 Legal Research"):
                st.session_state.chat_history.append({"role": "user", "content": "Perform research on current files."})
                st.session_state.chat_history.append({"role": "fast_analysis", "content": "Search the knowledge base for legal precedents and provide a detailed report."})
                st.rerun()
        with col3:
            if st.button("⚖️ Risk Assessment"):
                st.session_state.chat_history.append({"role": "user", "content": "Identify top 3 risks."})
                st.session_state.chat_history.append({"role": "fast_analysis", "content": "What are the top 3 critical legal risks found in the uploaded documents?"})
                st.rerun()
        
        # Chat input
        if user_input := st.chat_input("Ask about your documents or legal strategy..."):
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            # Add a placeholder for team analysis to be handled by the loop
            st.session_state.chat_history.append({"role": "team_analysis", "content": user_input})
            st.rerun()

if __name__ == "__main__":
    main()
