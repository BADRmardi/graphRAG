# Import necessary modules
from pathlib import Path
import base64

import streamlit as st
import streamlit.components.v1 as components  # For embedding custom HTML
from generate_knowledge_graph import generate_knowledge_graph

# Set up Streamlit page configuration
st.set_page_config(
    page_icon=None, 
    layout="wide",  # Use wide layout for better graph display
    initial_sidebar_state="auto", 
    menu_items=None
)

def image_to_base64(image_path: Path) -> str:
    """Convert an image file to base64 data URI."""
    if not image_path.exists():
        return ""
    try:
        with open(image_path, "rb") as img_file:
            img_data = base64.b64encode(img_file.read()).decode("utf-8")
            ext = image_path.suffix.lower()
            mime_types = {
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".png": "image/png",
                ".gif": "image/gif",
                ".webp": "image/webp",
            }
            mime_type = mime_types.get(ext, "image/jpeg")
            return f"data:{mime_type};base64,{img_data}"
    except Exception as e:
        st.sidebar.warning(f"Erreur lors du chargement de l'image {image_path}: {e}")
        return ""

def render_landing_page() -> None:
    """Read and render the HTML landing page with embedded images."""
    html_path = Path("app.html")
    
    if not html_path.exists():
        st.warning("Le fichier app.html n'a pas été trouvé.")
        return
    
    html = html_path.read_text(encoding="utf-8")
    
    # Map of image placeholders to actual files
    image_files = {
        "profile_photo.jpg": "WhatsApp Image 2025-08-25 à 10.58.21_7393c60d.jpg",
        "insa_logo.png": "insa-et-uphf-1-1024x215.png",
        "esith_logo.png": "Members_ESITH_logo_900_675.png",
    }
    
    # Convert images to base64 and replace in HTML
    for placeholder, actual_file in image_files.items():
        img_path = Path(actual_file)
        if img_path.exists():
            base64_img = image_to_base64(img_path)
            if base64_img:
                html = html.replace(f'src="{placeholder}"', f'src="{base64_img}"')
        else:
            st.sidebar.warning(f"Image non trouvée: {actual_file}")
    
    # Render the HTML
    components.html(html, height=1200, scrolling=True)

# Set the title of the app at the top
st.title("Knowledge Graph From Text")

# Sidebar section for user input method
st.sidebar.title("Input document")
input_method = st.sidebar.radio(
    "Choose an input method:",
    ["Upload txt", "Input text"],  # Options for uploading a file or manually inputting text
)

# Container for the output
output_container = st.container()

# Case 1: User chooses to upload a .txt file
if input_method == "Upload txt":
    # File uploader widget in the sidebar
    uploaded_file = st.sidebar.file_uploader(label="Upload file", type=["txt"])
    
    if uploaded_file is not None:
        # Read the uploaded file content and decode it as UTF-8 text
        text = uploaded_file.read().decode("utf-8")
 
        # Button to generate the knowledge graph
        if st.sidebar.button("Generate Knowledge Graph"):
            with st.spinner("Generating knowledge graph..."):
                # Call the function to generate the graph from the text
                net = generate_knowledge_graph(text)
                st.success("Knowledge graph generated successfully!")
                
                # Save the graph to an HTML file
                output_file = "knowledge_graph.html"
                net.save_graph(output_file) 

                # Display the graph in the output container
                with output_container:
                    HtmlFile = open(output_file, 'r', encoding='utf-8')
                    components.html(HtmlFile.read(), height=1000)

# Case 2: User chooses to directly input text
else:
    # Text area for manual input
    text = st.sidebar.text_area("Input text", height=300)

    if text:  # Check if the text area is not empty
        if st.sidebar.button("Generate Knowledge Graph"):
            with st.spinner("Generating knowledge graph..."):
                # Call the function to generate the graph from the input text
                net = generate_knowledge_graph(text)
                st.success("Knowledge graph generated successfully!")
                
                # Save the graph to an HTML file
                output_file = "knowledge_graph.html"
                net.save_graph(output_file) 

                # Display the graph in the output container
                with output_container:
                    HtmlFile = open(output_file, 'r', encoding='utf-8')
                    components.html(HtmlFile.read(), height=1000)

# Separator
st.markdown("---")

# Render landing page below the graph section
render_landing_page()
