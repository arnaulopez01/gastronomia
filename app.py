import streamlit as st
import requests
import folium
from streamlit_folium import st_folium

# --- CONFIGURACIÓN DE LA PÁgina ---
# Nota: El tema (oscuro/claro) se establece en el archivo .streamlit/config.toml
st.set_page_config(
    page_title="GastronomIA",
    page_icon="🍴",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- ESTILOS CSS PERSONALIZADOS ---
st.markdown("""
<style>
    /* Estilo para el botón principal */
    .stButton>button {
        background-color: #FF4B4B;
        color: white;
        font-size: 20px;
        font-weight: bold;
        padding: 12px 28px;
        border-radius: 8px;
        border: none;
        width: 100%;
        box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
    }
    .stButton>button:hover {
        background-color: #E03C3C;
        box-shadow: 0 6px 12px 0 rgba(0,0,0,0.3);
    }
</style>
""", unsafe_allow_html=True)

# --- DATOS AMPLIADOS DE COCINAS ---
CUISINES = {
    # --- América ---
    "Mexicana": {"ingredients": ["Chile", "Maíz", "Frijoles", "Tomate", "Cilantro", "Cebolla", "Aguacate", "Lima", "Ajo", "Carne de cerdo"], "flavors": ["Picante", "Fresco", "Cítrico", "Ahumado", "Terroso"], "location": [23.6345, -102.5528]},
    "Peruana": {"ingredients": ["Ají Amarillo", "Lima", "Cilantro", "Cebolla morada", "Pescado blanco", "Maíz (choclo)", "Boniato (camote)", "Patatas", "Quinoa", "Leche de tigre"], "flavors": ["Cítrico", "Picante", "Fresco", "Ácido", "Sabroso"], "location": [-9.1900, -75.0152]},
    "Argentina": {"ingredients": ["Carne de res", "Chimichurri", "Vino Malbec", "Dulce de leche", "Provoleta", "Empanadas", "Morcilla", "Chorizo", "Yerba mate", "Pimientos"], "flavors": ["Ahumado", "Sabroso", "Herbáceo", "Robusto", "Cremoso"], "location": [-34.6037, -58.3816]},
    "Brasileña": {"ingredients": ["Frijoles negros", "Carne seca", "Farofa (harina de yuca)", "Aceite de palma (dendê)", "Leche de coco", "Queso de minas", "Cachaça", "Guaraná", "Yuca", "Pescado"], "flavors": ["Sabroso", "Rico", "Ahumado", "Terroso", "Agridulce"], "location": [-15.8267, -47.9218]},
    "Caribeña (Jamaica)": {"ingredients": ["Pimienta de Jamaica (Allspice)", "Chile Scotch Bonnet", "Tomillo", "Cebolleta", "Leche de coco", "Plátano macho", "Ron", "Jengibre", "Pollo", "Arroz y guisantes"], "flavors": ["Picante", "Aromático", "Ahumado (Jerk)", "Dulce", "Especiado"], "location": [18.1096, -77.2975]},
    "Sureña (EE.UU.)": {"ingredients": ["Pollo frito", "Harina de maíz", "Col rizada", "Manteca de cerdo", "Salsa barbacoa", "Nueces pecanas", "Boniato", "Suero de leche", "Okra", "Camarones"], "flavors": ["Rico", "Sabroso", "Ahumado", "Reconfortante", "Dulce"], "location": [33.7490, -84.3880]},
    "Canadiense": {"ingredients": ["Jarabe de arce", "Queso en grano (Poutine)", "Salmón ahumado", "Carne de caza", "Bacon", "Patatas", "Tourtière (pastel de carne)", "Mantequilla", "Arándanos", "Nanaimo bars"], "flavors": ["Dulce y salado", "Reconfortante", "Ahumado", "Rico", "Sabroso"], "location": [45.4215, -75.6972]},

    # --- Europa ---
    "Italiana": {"ingredients": ["Aceite de Oliva", "Tomate", "Ajo", "Albahaca", "Pasta", "Queso Parmesano", "Orégano", "Vino tinto", "Champiñones", "Prosciutto"], "flavors": ["Sabroso", "Herbáceo", "Aromático", "Robusto", "Fresco"], "location": [41.8719, 12.5674]},
    "Francesa": {"ingredients": ["Mantequilla", "Vino (blanco/tinto)", "Nata", "Ajo", "Cebolla", "Tomillo", "Hoja de Laurel", "Quesos (Brie, Roquefort)", "Champiñones", "Mostaza de Dijon"], "flavors": ["Rico", "Cremoso", "Sabroso", "Herbáceo", "Sofisticado"], "location": [46.2276, 2.2137]},
    "Española": {"ingredients": ["Aceite de Oliva", "Ajo", "Pimentón (dulce/picante)", "Jamón Serrano", "Chorizo", "Azafrán", "Pimiento", "Cebolla", "Vino de Jerez", "Mariscos"], "flavors": ["Ahumado", "Sabroso", "Aromático", "Robusto", "Salado"], "location": [40.4168, -3.7038]},
    "Griega": {"ingredients": ["Queso Feta", "Aceitunas Kalamata", "Orégano", "Limón", "Yogur", "Menta", "Cordero", "Berenjena", "Miel", "Masa filo"], "flavors": ["Salado", "Ácido", "Fresco", "Herbáceo", "Robusto"], "location": [39.0742, 21.8243]},
    "Rusa": {"ingredients": ["Remolacha (Borsch)", "Crema agria (Smetana)", "Eneldo", "Patatas", "Repollo", "Pelmeni (dumplings)", "Pan de centeno", "Caviar", "Ternera (Stroganoff)", "Blinis"], "flavors": ["Terroso", "Ácido", "Reconfortante", "Sabroso", "Rico"], "location": [55.7558, 37.6173]},
    "Turca": {"ingredients": ["Cordero", "Yogur", "Berenjena", "Tomate", "Perejil", "Menta", "Zumaque", "Melaza de granada", "Pan plano", "Bulgur"], "flavors": ["Sabroso", "Ácido", "Fresco", "Ahumado", "Herbáceo"], "location": [39.9334, 32.8597]},

    # --- Asia ---
    "Japonesa": {"ingredients": ["Arroz", "Salsa de Soja", "Alga Nori", "Wasabi", "Jengibre encurtido", "Mirin", "Sake", "Dashi", "Pescado fresco (atún/salmón)", "Setas Shiitake"], "flavors": ["Umami", "Salado", "Delicado", "Fresco", "Sutilmente dulce"], "location": [36.2048, 138.2529]},
    "China": {"ingredients": ["Salsa de Soja", "Aceite de Sésamo", "Jengibre", "Ajo", "Cebolleta (cebollino)", "Vinagre de Arroz", "Salsa de Ostras", "Pimienta de Sichuan", "Anís estrellado", "Tofu"], "flavors": ["Salado", "Umami", "Agridulce", "Aromático", "Picante (Ma La)"], "location": [35.8617, 104.1954]},
    "India": {"ingredients": ["Garam Masala", "Cúrcuma", "Comino", "Lentejas", "Yogur", "Ghee (mantequilla clarificada)", "Jengibre", "Ajo", "Cilantro", "Chile en polvo"], "flavors": ["Especiado", "Aromático", "Terroso", "Picante", "Cremoso"], "location": [20.5937, 78.9629]},
    "Tailandesa": {"ingredients": ["Leche de Coco", "Hierba de Limón (Lemongrass)", "Galanga", "Salsa de Pescado", "Lima Kaffir", "Curry (rojo/verde)", "Chile tailandés", "Cilantro", "Ajo", "Azúcar de palma"], "flavors": ["Agridulce", "Picante", "Cremoso", "Cítrico", "Umami"], "location": [15.8700, 100.9925]},
    "Coreana": {"ingredients": ["Gochujang (pasta de chile)", "Kimchi", "Aceite de sésamo", "Salsa de soja", "Ajo", "Jengibre", "Cebolleta", "Doenjang (pasta de soja)", "Carne de res (bulgogi)", "Arroz"], "flavors": ["Picante", "Fermentado", "Umami", "Salado", "Ligeramente dulce"], "location": [35.9078, 127.7669]},
    "Vietnamita": {"ingredients": ["Salsa de pescado (Nuoc Mam)", "Hierbabuena", "Cilantro", "Anís estrellado", "Fideos de arroz", "Brotes de soja", "Lima", "Hierba de limón", "Carne de res", "Chalotas"], "flavors": ["Fresco", "Umami", "Herbáceo", "Aromático", "Ligero"], "location": [21.0285, 105.8542]},

    # --- África ---
    "Marroquí": {"ingredients": ["Cuscús", "Comino", "Cilantro", "Cúrcuma", "Canela", "Jengibre", "Limones en conserva", "Aceitunas", "Frutos secos (albaricoques, ciruelas)", "Cordero"], "flavors": ["Dulce y Salado", "Terroso", "Especiado", "Aromático", "Cálido"], "location": [31.7917, -7.0926]},
    "Etíope": {"ingredients": ["Berbere (mezcla de especias)", "Injera (pan plano)", "Lentejas", "Niter kibbeh (mantequilla clarificada)", "Carne de cordero", "Collard greens", "Ayib (queso fresco)", "Jengibre", "Ajo", "Cebolla"], "flavors": ["Picante", "Complejo", "Ácido", "Terroso", "Aromático"], "location": [9.0054, 38.7578]},
    "Nigeriana": {"ingredients": ["Arroz Jollof", "Aceite de palma", "Plátano macho", "Ñame", "Pimiento", "Cebolla", "Tomate", "Pescado ahumado", "Egusi (semillas de melón)", "Hojas amargas"], "flavors": ["Sabroso", "Picante", "Rico", "Ahumado", "Contundente"], "location": [9.0820, 8.6753]},
    "Senegalesa": {"ingredients": ["Pescado (Thiof)", "Arroz", "Pasta de tomate", "Tamarindo", "Cacahuetes", "Batata", "Yuca", "Gombo", "Chile habanero", "Cebolla"], "flavors": ["Sabroso", "Ácido", "Rico", "Ligeramente picante", "Umami"], "location": [14.7167, -17.4677]},
    "Sudafricana": {"ingredients": ["Carne (Braai/Barbacoa)", "Bobotie (carne con especias)", "Chakalaka (relish de verduras)", "Biltong (carne seca)", "Pap (gachas de maíz)", "Rooibos", "Albaricoques secos", "Curry en polvo", "Cilantro", "Cebolla"], "flavors": ["Ahumado", "Dulce y salado", "Especiado", "Robusto", "Afrutado"], "location": [-30.5595, 22.9375]},

    # --- Oceanía ---
    "Australiana": {"ingredients": ["Cordero", "Barramundi (pescado)", "Nueces de macadamia", "Vegemite", "Tomillo limón", "Carne de canguro", "Pavlova", "Remolacha", "Salsa de carne", "Pastel de carne"], "flavors": ["Sabroso", "Fresco", "Ahumado", "Umami", "Ligero"], "location": [-33.8688, 151.2093]},
    "Neozelandesa": {"ingredients": ["Cordero", "Mejillones de labios verdes", "Kiwi", "Kumara (boniato)", "Hangi (cocción bajo tierra)", "Manuka (miel)", "Pescado y patatas fritas", "Feijoa", "Vino Sauvignon Blanc", "Pavlova"], "flavors": ["Terroso", "Ahumado", "Fresco", "Sabroso", "Dulce"], "location": [-41.2865, 174.7762]},
    "Hawaiana": {"ingredients": ["Atún Ahi (Poke)", "Cerdo Kalua", "Sal marina", "Piña", "Taro (Poi)", "Leche de coco", "Macadamia", "Alga (Limu)", "Arroz", "Jengibre"], "flavors": ["Fresco", "Salado", "Ahumado", "Dulce", "Umami"], "location": [21.3069, -157.8583]},
    "Fiyiana": {"ingredients": ["Leche de coco", "Pescado (Ika)", "Taro", "Yuca", "Lima", "Chile", "Cebolla", "Tomate", "Fruta del pan", "Espinacas"], "flavors": ["Cremoso", "Cítrico", "Fresco", "Tropical", "Ligero"], "location": [-17.7134, 178.0650]},
    "Samoana": {"ingredients": ["Taro", "Leche de coco", "Fruta del pan", "Plátano", "Pescado", "Palusami (hojas de taro con coco)", "Cerdo", "Lima", "Cebolla", "Sal"], "flavors": ["Cremoso", "Rico", "Terroso", "Sabroso", "Reconfortante"], "location": [-13.7590, -172.1046]}
}
DISH_TYPES = ["No especificado","Plato Principal", "Entrante", "Sopa", "Ensalada", "Aperitivo", "Postre"]
FOOD_CATEGORIES = [
    "No especificado", "Bebida", "Guarnición / Acompañamiento", "Salsa / Aderezo",
    "Panadería / Repostería", "Desayuno / Brunch", "Snack / Merienda",
    "Plato único / One-pot", "Pasta", "Pizza", "Sandwich / Bocadillo",
    "Street food / Tapa"
]


# --- FUNCIONES MODULARES ---

def display_map():
    m = folium.Map(location=[25, 0], zoom_start=2, tiles="CartoDB positron")
    for cuisine, data in CUISINES.items():
        folium.Marker(
            location=data["location"],
            popup=cuisine,
            tooltip=cuisine,
            icon=folium.Icon(color='red', icon='utensils', prefix='fa')
        ).add_to(m)
    return st_folium(m, width=700, height=450)

def build_prompt(cuisine, ingredients, flavors, dish_type, food_category, user_ingredients, restrictions):
    prompt = f"""
    Actúa como un chef de clase mundial, creativo y apasionado. Tu misión es crear una receta espectacular y fácil de seguir para un cocinero aficionado.

    **Especificaciones:**
    - **Inspiración Culinaria:** {cuisine}
    - **Ingredientes Clave:** {', '.join(ingredients) if ingredients else 'Sorpréndeme con los ingredientes característicos.'}
    - **Perfil de Sabor:** {', '.join(flavors) if flavors else 'Busco un sabor equilibrado y representativo.'}
    - **Tipo de Plato:** {dish_type}
    - **Categoría de Comida:** {food_category if food_category != "No especificado" else 'No especificada.'}
    - **Ingredientes del Usuario:** {user_ingredients if user_ingredients else 'No especificados.'} (Incorpora estos si es posible).
    - **Restricciones Dietéticas:** {restrictions if restrictions else 'Ninguna.'}

    **Formato Requerido (Markdown):**
    ### **Nombre del Plato:** (Un nombre creativo)
    **Descripción:** (Un párrafo corto y apetitoso)
    **Ingredientes:**
    * (Cantidad) de (Ingrediente)
    * ...
    **Instrucciones:**
    1. (Paso 1)
    2. (Paso 2)
    ...
    **Dato Curioso:** (Un dato interesante sobre la receta o cultura)
    """
    return prompt

def generate_recipe(prompt):
    api_key = st.secrets.get("OPENROUTER_API_KEY")
    if not api_key:
        st.error("API Key de OpenRouter no encontrada. Por favor, configúrala en tus secretos de Streamlit.")
        return None

    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": "meta-llama/llama-3.1-70b-instruct", "messages": [{"role": "user", "content": prompt}]},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']
    except requests.exceptions.RequestException as e:
        st.error(f"Error de conexión con la API: {e}")
        return None
    except KeyError:
        st.error("Respuesta inesperada de la API. Inténtalo de nuevo.")
        return None

# --- INICIALIZACIÓN DEL ESTADO DE LA SESIÓN ---
if 'cuisine_selection' not in st.session_state:
    st.session_state.cuisine_selection = None
if 'generated_recipe' not in st.session_state:
    st.session_state.generated_recipe = None

# --- INTERFAZ DE USUARIO ---
st.title("GastronomIA")
st.markdown("#### ¡Crea recetas únicas y deliciosas con el poder de la IA!")

st.divider()

# --- SECCIÓN 1: INSPIRACIÓN ---
st.markdown("### 1. Elige un tipo de cocina")
st.write("Haz clic en un marcador en el mapa para seleccionar una cocina:")
map_data = display_map()

if map_data and map_data.get('last_object_clicked_popup'):
    st.session_state.cuisine_selection = map_data['last_object_clicked_popup']

if st.session_state.cuisine_selection:
    cuisine_data = CUISINES[st.session_state.cuisine_selection]
    st.info(f"Cocina seleccionada: **{st.session_state.cuisine_selection}**")
    selected_ingredients = st.multiselect("Ingredientes clave sugeridos:", options=cuisine_data["ingredients"])
    selected_flavors = st.multiselect("Perfiles de sabor deseados:", options=cuisine_data["flavors"])
else:
    st.warning("Selecciona una cocina en el mapa para empezar.")
    selected_ingredients, selected_flavors = [], []

dish_type = st.selectbox("Tipo de plato:", options=DISH_TYPES, index=0)
food_category = st.selectbox("Categoría de comida (opcional):", options=FOOD_CATEGORIES, index=0)

st.divider()

# --- SECCIÓN 2: PERSONALIZACIÓN ---
st.markdown("### 2. Personaliza tu receta")
user_ingredients = st.text_area("¿Qué tienes en tu nevera o despensa?", placeholder="Ej: pechuga de pollo, 1 pimiento verde, arroz...")
dietary_restrictions = st.text_input("¿Alguna restricción dietética?", placeholder="Ej: vegetariano, sin gluten, sin lactosa...")

st.divider()

# --- BOTÓN DE GENERACIÓN ---
if st.button("¡A cocinar!🍴"):
    if not st.session_state.cuisine_selection:
        st.warning("Por favor, selecciona una cocina en el mapa para empezar.")
    else:
        with st.spinner("Tu chef personal está pensando... ¡Esto puede tardar un momento!"):
            prompt = build_prompt(st.session_state.cuisine_selection, selected_ingredients, selected_flavors, dish_type, food_category, user_ingredients, dietary_restrictions)
            st.session_state.generated_recipe = generate_recipe(prompt)
            if st.session_state.generated_recipe:
                st.balloons()

# --- MOSTRAR RECETA GENERADA ---
if st.session_state.generated_recipe:
    st.header("¡Aquí tienes tu receta personalizada!")
    st.markdown(st.session_state.generated_recipe)

