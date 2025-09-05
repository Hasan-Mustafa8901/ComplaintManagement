## services/ui/header.py
import streamlit as st

def render_header(username="User", header_height=80, logo_url="https://placehold.co/36/white/black?text=LOGO&font=oswald"):
    """
    Render a fixed custom header with logo, title, and user info.
    Sidebar is pushed below the header. Custom header stays in front.
    """
    st.markdown(f"""
    <style>
    /* Hide only unwanted UI but keep header structure for expand button */
    #MainMenu {{display: none !important;}}
    header[data-testid="stHeader"] [data-testid="stAppDeployButton"] {{display: none !important;}}
    header[data-testid="stHeader"] [data-testid="stToolbarActions"] {{display: none !important;}}
    header[data-testid="stHeader"] [data-testid="stStatusWidget"] {{display: none !important;}}

    /* Make default header background transparent so custom one shows */
    header[data-testid="stHeader"] {{
        background: transparent !important;
        position: relative;
        z-index: 1;
    }}

    /* Keep expand/collapse buttons functional and above */
    header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
    header[data-testid="stHeader"] [data-testid="stSidebarCollapseButton"] {{
        margin-top:160px !important;
        z-index: 10001 !important;
    }}

    /* Push ONLY the sidebar down */
    section[data-testid="stSidebar"] {{
        margin-top: {header_height}px !important;
    }}

    /* --- Custom header styling --- */
    .custom-header {{
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        height: {header_height}px;
        background-color: #247fd4;
        color: white;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 10px 20px;
        z-index: 10000; /* bring to front */
        box-shadow: 0 2px 6px rgba(0,0,0,0.25);
    }}

    .custom-header .title-block {{
        display: flex;
        flex-direction: column;
        gap: 0; /* remove extra space */
        line-height: 1.1;
    }}

    .custom-header h2 {{
        margin: 0 !important;
        font-size: 20px !important;
        font-weight: 700 !important;
        line-height: 1.05 !important;
    }}

    .custom-header p {{
        margin: 0 !important;
        font-size: 14px !important;
        color: #d0d0d0 !important;
        line-height: 1.05 !important;
    }}
    .custom-header .title-block h2,
    .custom-header .title-block p {{
    margin: 2px !important;
    padding: 0 !important;
    color:#f8f9fa;
    }}
    </style>

    <!-- Custom Header -->
    <div class="custom-header">
        <div style="display:flex; align-items:center; gap:12px;">
            <img src="{logo_url}" style="height:36px;">
            <div class="title-block">
                <h2>Complaint Management System</h2>
                <p>Internal Use Only - Hyundai Dealerships</p>
            </div>
        </div>
        <div style="font-size:14px;">
            Logged in as: <b style="color:#00c0f2;">{username}</b>
        </div>
    </div>
    """, unsafe_allow_html=True)


# services/ui/custom_header.py
# import streamlit as st

# def inject_header_css(header_height: int = 80):
#     """Inject CSS only once for the custom header and layout fixes."""
#     if "header_css_injected" not in st.session_state:
#         st.markdown(f"""
#         <style>
#         /* Hide Streamlit chrome except expand button */
#         #MainMenu {{display: none !important;}}
#         header[data-testid="stHeader"] [data-testid="stMainMenu"] {{display: none !important;}}
#         header[data-testid="stHeader"] [data-testid="stAppDeployButton"] {{display: none !important;}}
#         header[data-testid="stHeader"] [data-testid="stToolbarActions"] {{display: none !important;}}
#         header[data-testid="stHeader"] [data-testid="stStatusWidget"] {{display: none !important;}}

#         /* KEEP expand button */
#         header[data-testid="stHeader"] [data-testid="stExpandSidebarButton"] {{
#             display: inline-flex !important;
#             visibility: visible !important;
#         }}

#         /* Custom header */
#         .custom-header {{
#             position: fixed;
#             top: 0;
#             left: 0;
#             right: 0;
#             height: {header_height}px;
#             background-color: #247fd4;
#             color: white;
#             display: flex;
#             align-items: center;
#             justify-content: space-between;
#             padding: 10px 20px;
#             z-index: 9999;
#             box-shadow: 0 2px 6px rgba(0,0,0,0.25);
#         }}

#         /* Title block styling */
#         .custom-header .title-block {{
#             display: flex;
#             flex-direction: column;
#             gap: 2px;   /* tighter spacing between h2 and p */
#             line-height: 1.1;
#         }}
#         .custom-header h2,
#         .custom-header p {{
#             margin: 0 !important;
#             padding: 0 !important;
#         }}
#         .custom-header h2 {{
#             font-size: 20px !important;
#             font-weight: 700 !important;
#         }}
#         .custom-header p {{
#             font-size: 14px !important;
#             color: #d0d0d0 !important;
#         }}

#         /* Push the app content down below header */
#         div[data-testid="stAppViewContainer"] {{
#             margin-top: {header_height}px !important;
#         }}
#         </style>
#         """, unsafe_allow_html=True)
#         st.session_state["header_css_injected"] = True


# def render_header(username="User", logo_url="https://placehold.co/36/white/black?text=LOGO"):
#     """Render only the header HTML block (CSS injected once globally)."""
#     st.markdown(f"""
#     <div class="custom-header">
#         <div style="display:flex; align-items:center; gap:12px;">
#             <img src="{logo_url}" style="height:36px;">
#             <div class="title-block">
#                 <h2>Complaint Management System</h2>
#                 <p>Internal Use Only – Hyundai Dealerships</p>
#             </div>
#         </div>
#         <div style="font-size:14px;">
#             Logged in as: <b style="color:#00c0f2;">{username}</b>
#         </div>
#     </div>
#     """, unsafe_allow_html=True)
