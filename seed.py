from pymongo import MongoClient

# Pega aquí tu cadena de conexión completa de MongoDB Atlas entre las comillas
MONGO_URI = "mongodb+srv://paulinagarcia_db_user:jzFuUtDIHNU2GlGD@cluster0.j5bk6c4.mongodb.net/"

client = MongoClient(MONGO_URI)
db = client["puntoventaGCP"]

# ==============================================================================
# 1. 50 CATEGORÍAS DE TIENDA DE ABARROTES
# ==============================================================================
categorias = [
    {"nombre": "Abarrotes", "descripcion": "Despensa básica, granos, semillas y aceite"},
    {"nombre": "Bebidas y Refresh", "descripcion": "Refrescos, jugos, aguas y bebidas energéticas"},
    {"nombre": "Botanas y Galletas", "descripcion": "Papas, frituras, galletas dulces y saladas"},
    {"nombre": "Lácteos y Derivados", "descripcion": "Leches, cremas, quesos y yogures"},
    {"nombre": "Panadería y Tortillería", "descripcion": "Pan de caja, pan dulce, tortillas y tostadas"},
    {"nombre": "Carnes Frías y Embutidos", "descripcion": "Jamón, salchichas, tocino y chorizo"},
    {"nombre": "Hielo y Helados", "descripcion": "Helados, paletas de hielo y bolsas de hielo"},
    {"nombre": "Dulcería y Confitería", "descripcion": "Chocolates, dulces, gomitas y chicles"},
    {"nombre": "Higiene y Cuidado Personal", "descripcion": "Jabones, champú, pasta dental y desodorantes"},
    {"nombre": "Limpieza del Hogar", "descripcion": "Detergentes, cloro, limpiadores y suavizantes"},
    {"nombre": "Jarciería y Accesorios", "descripcion": "Escobas, trapeadores, fibras y bolsas de basura"},
    {"nombre": "Comida Preparada y Enlatados", "descripcion": "Sopas instantáneas, atún, chiles y frijoles en lata"},
    {"nombre": "Salsas y Aderezos", "descripcion": "Mayonesa, cátsup, mostaza y salsas picantes"},
    {"nombre": "Cereales y Avena", "descripcion": "Cereales de caja, avena y barras de cereal"},
    {"nombre": "Café, Té y Endulzantes", "descripcion": "Café soluble y de grano, tés, azúcar y miel"},
    {"nombre": "Condimentos y Especias", "descripcion": "Sal, pimienta, consomé, ajo y especias"},
    {"nombre": "Harinas y Repostería", "descripcion": "Harina de trigo, harina de maíz y polvos para hornear"},
    {"nombre": "Huevo y Granel", "descripcion": "Huevo por pieza o cartón, arroz y frijol a granel"},
    {"nombre": "Frutas y Verduras", "descripcion": "Verduras, frutas frescas y hierbas de cocina"},
    {"nombre": "Bebés y Maternidad", "descripcion": "Pañales desechables, toallitas húmedas y fórmulas"},
    {"nombre": "Mascotas", "descripcion": "Alimento en sobre y bulto para perros y gatos"},
    {"nombre": "Farmacia y Botiquín", "descripcion": "Analgésicos básicos, antiácidos, sueros y curitas"},
    {"nombre": "Ferretería y Eléctrico", "descripcion": "Focos, pilas AA y AAA, cinta aislante y pegamento"},
    {"nombre": "Desechables y Empaques", "descripcion": "Platos, vasos desechables, servilletas y aluminio"},
    {"nombre": "Cervezas", "descripcion": "Cerveza en lata, botella, caguama y cartón"},
    {"nombre": "Vinos y Licores", "descripcion": "Tequila, ron, brandy, vodka y destilados"},
    {"nombre": "Tabaco y Encendedores", "descripcion": "Cajetillas de cigarrillos, encendedores y cerillos"},
    {"nombre": "Pastas y Sopas", "descripcion": "Espagueti, fideo, codito y sopas de pasta"},
    {"nombre": "Aceites y Mantecas", "descripcion": "Aceite vegetal, aceite de oliva y manteca"},
    {"nombre": "Leches Especiales y Vegetales", "descripcion": "Leche deslactosada, light, evaporada y condensada"},
    {"nombre": "Jugos y Néctares", "descripcion": "Jugos en cartón, lata y botella"},
    {"nombre": "Aguas Purificadas y Minerales", "descripcion": "Agua natural embotellada, mineral y garrafón"},
    {"nombre": "Bebidas Isotónicas y Energéticas", "descripcion": "Sueros hidratantes y bebidas energizantes"},
    {"nombre": "Chocolates y Polvos para Leche", "descripcion": "Chocolate en polvo, tablillas y modificadores"},
    {"nombre": "Mermeladas y Untables", "descripcion": "Mermelada, cajeta, crema de avellana y cacahuate"},
    {"nombre": "Veladoras e Iluminación", "descripcion": "Veladoras de vaso, velas blancas y linternas"},
    {"nombre": "Insecticidas y Control de Plagas", "descripcion": "Aerosoles contra mosquitos, cucarachas y espirales"},
    {"nombre": "Papel Higiénico y Servilletas", "descripcion": "Papel sanitario, toallas de cocina y pañuelos"},
    {"nombre": "Cuidado Bucal", "descripcion": "Pastas dentales, cepillos de dientes y enjuague"},
    {"nombre": "Protección Femenina", "descripcion": "Toallas sanitarias, pantiprotectores y tampones"},
    {"nombre": "Afeitado y Cuidado Masculino", "descripcion": "Rastrillos desechables, espuma y loción"},
    {"nombre": "Cacahuates y Semillas", "descripcion": "Cacahuates japoneses, enchilados, pepitas y nueces"},
    {"nombre": "Pan Dulce Empaquetado", "descripcion": "Roles, mantecadas, donas y pastelitos"},
    {"nombre": "Tostadas y Totopos", "descripcion": "Tostadas horneadas, fritas y totopos de maíz"},
    {"nombre": "Quesos y Cremas", "descripcion": "Queso panela, oaxaca, manchego y crema ácida"},
    {"nombre": "Yogures y Postres Fríos", "descripcion": "Yogur bebible, batido, gelatinas y flanes"},
    {"nombre": "Chiles y Conservas", "descripcion": "Chiles jalapeños, chipotles, elotes y champiñones"},
    {"nombre": "Purés y Concentrados de Tomate", "descripcion": "Puré de tomate condimentado y caldillos"},
    {"nombre": "Suavizantes y Cuidado de Ropa", "descripcion": "Suavizante de telas, quitamanchas y jabón de barra"},
    {"nombre": "Lavatrastes y Cocina", "descripcion": "Jabón líquido para trastes, fibras y esponjas"}
]

# ==============================================================================
# 2. 52 MARCAS REALES DE TIENDA DE ABARROTES
# ==============================================================================
marcas = [
    {"nombre": "Coca-Cola", "origen": "EE.UU.", "proveedor": "The Coca-Cola Company", "distribuidor": "FEMSA"},
    {"nombre": "Pepsi", "origen": "EE.UU.", "proveedor": "PepsiCo", "distribuidor": "GEPP"},
    {"nombre": "Sabritas", "origen": "México", "proveedor": "PepsiCo México", "distribuidor": "Sabritas"},
    {"nombre": "Barcel", "origen": "México", "proveedor": "Grupo Bimbo", "distribuidor": "Barcel"},
    {"nombre": "Bimbo", "origen": "México", "proveedor": "Grupo Bimbo", "distribuidor": "Bimbo"},
    {"nombre": "Marinela", "origen": "México", "proveedor": "Grupo Bimbo", "distribuidor": "Marinela"},
    {"nombre": "Gamesa", "origen": "México", "proveedor": "PepsiCo México", "distribuidor": "Gamesa"},
    {"nombre": "Lala", "origen": "México", "proveedor": "Grupo Lala", "distribuidor": "Lala"},
    {"nombre": "Alpura", "origen": "México", "proveedor": "Ganaderos Productores de Leche Pura", "distribuidor": "Alpura"},
    {"nombre": "La Costeña", "origen": "México", "proveedor": "Conservas La Costeña", "distribuidor": "La Costeña"},
    {"nombre": "Herdez", "origen": "México", "proveedor": "Grupo Herdez", "distribuidor": "Herdez"},
    {"nombre": "McCormick", "origen": "EE.UU.", "proveedor": "Grupo Herdez", "distribuidor": "Herdez"},
    {"nombre": "Knorr", "origen": "Alemania", "proveedor": "Unilever", "distribuidor": "Unilever México"},
    {"nombre": "Maggi", "origen": "Suiza", "proveedor": "Nestlé", "distribuidor": "Nestlé México"},
    {"nombre": "Nescafé", "origen": "Suiza", "proveedor": "Nestlé", "distribuidor": "Nestlé México"},
    {"nombre": "La Moderna", "origen": "México", "proveedor": "Grupo La Moderna", "distribuidor": "La Moderna"},
    {"nombre": "Verde Valle", "origen": "México", "proveedor": "Verde Valle", "distribuidor": "Verde Valle"},
    {"nombre": "Nutrioli", "origen": "México", "proveedor": "Ragasa", "distribuidor": "Ragasa"},
    {"nombre": "1-2-3", "origen": "México", "proveedor": "Fábrica de Jabón La Corona", "distribuidor": "La Corona"},
    {"nombre": "Roma", "origen": "México", "proveedor": "Fábrica de Jabón La Corona", "distribuidor": "La Corona"},
    {"nombre": "Foca", "origen": "México", "proveedor": "Fábrica de Jabón La Corona", "distribuidor": "La Corona"},
    {"nombre": "Zote", "origen": "México", "proveedor": "Fábrica de Jabón La Corona", "distribuidor": "La Corona"},
    {"nombre": "Cloralex", "origen": "México", "proveedor": "Industrias AlEn", "distribuidor": "AlEn"},
    {"nombre": "Pinol", "origen": "México", "proveedor": "Industrias AlEn", "distribuidor": "AlEn"},
    {"nombre": "Ensueño", "origen": "México", "proveedor": "Industrias AlEn", "distribuidor": "AlEn"},
    {"nombre": "Salvo", "origen": "EE.UU.", "proveedor": "Procter & Gamble", "distribuidor": "P&G México"},
    {"nombre": "Ariel", "origen": "EE.UU.", "proveedor": "Procter & Gamble", "distribuidor": "P&G México"},
    {"nombre": "Ace", "origen": "EE.UU.", "proveedor": "Procter & Gamble", "distribuidor": "P&G México"},
    {"nombre": "Colgate", "origen": "EE.UU.", "proveedor": "Colgate-Palmolive", "distribuidor": "Colgate-Palmolive"},
    {"nombre": "Palmolive", "origen": "EE.UU.", "proveedor": "Colgate-Palmolive", "distribuidor": "Colgate-Palmolive"},
    {"nombre": "Pétalo", "origen": "México", "proveedor": "Kimberly-Clark de México", "distribuidor": "Kimberly-Clark"},
    {"nombre": "Kleenex", "origen": "EE.UU.", "proveedor": "Kimberly-Clark de México", "distribuidor": "Kimberly-Clark"},
    {"nombre": "Huggies", "origen": "EE.UU.", "proveedor": "Kimberly-Clark de México", "distribuidor": "Kimberly-Clark"},
    {"nombre": "Kotex", "origen": "EE.UU.", "proveedor": "Kimberly-Clark de México", "distribuidor": "Kimberly-Clark"},
    {"nombre": "FUD", "origen": "México", "proveedor": "Sigma Alimentos", "distribuidor": "Sigma"},
    {"nombre": "San Rafael", "origen": "México", "proveedor": "Sigma Alimentos", "distribuidor": "Sigma"},
    {"nombre": "Yoplait", "origen": "Francia", "proveedor": "Sigma Alimentos", "distribuidor": "Sigma"},
    {"nombre": "Holanda", "origen": "México", "proveedor": "Unilever", "distribuidor": "Helados Holanda"},
    {"nombre": "Jumex", "origen": "México", "proveedor": "Grupo Jumex", "distribuidor": "Jumex"},
    {"nombre": "Boing", "origen": "México", "proveedor": "Sociedad Cooperativa Trabajadores de Pascual", "distribuidor": "Pascual"},
    {"nombre": "Bonafont", "origen": "México", "proveedor": "Grupo Danone", "distribuidor": "Bonafont"},
    {"nombre": "Electrolit", "origen": "México", "proveedor": "Laboratorios PiSA", "distribuidor": "PiSA"},
    {"nombre": "Grupo Modelo", "origen": "México", "proveedor": "AB InBev", "distribuidor": "Modelo"},
    {"nombre": "Maruchan", "origen": "Japón", "proveedor": "Toyo Suisan", "distribuidor": "Maruchan México"},
    {"nombre": "Dolores", "origen": "México", "proveedor": "Pescados Industrializados", "distribuidor": "Pinsa"},
    {"nombre": "Valentina", "origen": "México", "proveedor": "Salsa Tamazula", "distribuidor": "Tamazula"},
    {"nombre": "Kellogg's", "origen": "EE.UU.", "proveedor": "Kellanova", "distribuidor": "Kellogg México"},
    {"nombre": "Pedigree", "origen": "EE.UU.", "proveedor": "Mars Incorporated", "distribuidor": "Mars México"},
    {"nombre": "Tempra", "origen": "Reino Unido", "proveedor": "Reckitt Benckiser", "distribuidor": "Casa Saba"},
    {"nombre": "Duracell", "origen": "EE.UU.", "proveedor": "Berkshire Hathaway", "distribuidor": "Duracell México"},
    {"nombre": "Trident", "origen": "EE.UU.", "proveedor": "Mondelēz International", "distribuidor": "Mondelēz México"},
    {"nombre": "Las Chidas", "origen": "México", "proveedor": "Botanas Las Chidas", "distribuidor": "Botanas Las Chidas"}
]

# ==============================================================================
# 3. 256 PRODUCTOS DE TIENDA DE ABARROTES
# Formato: (nombre, descripcion, p_compra, p_venta, inventario, categoria, marca)
# ==============================================================================
catalogo_raw = [
    # --- BEBIDAS Y REFRESH (25) ---
    ("Refresco Coca-Cola 600 ml No Retornable", "Refresco sabor cola en botella de plástico PET", 14.5, 20.0, 48, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Coca-Cola 2.5 L No Retornable", "Refresco sabor cola familiar botella PET", 31.0, 42.0, 24, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Coca-Cola 3 L Retornable", "Refresco sabor cola envase retornable", 29.0, 39.0, 20, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Coca-Cola Sin Azúcar 600 ml", "Refresco sabor cola sin calorías botella PET", 14.0, 19.0, 30, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Coca-Cola Lata 355 ml", "Refresco sabor cola en lata de aluminio", 13.0, 18.0, 36, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Sprite 600 ml", "Refresco sabor lima-limón botella PET", 14.0, 19.0, 24, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Fanta Naranja 600 ml", "Refresco sabor naranja botella PET", 14.0, 19.0, 24, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Sidral Mundet 600 ml", "Refresco sabor manzana botella PET", 14.0, 19.0, 24, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Fresca Toronja 600 ml", "Refresco sabor toronja botella PET", 14.0, 19.0, 20, "Bebidas y Refresh", "Coca-Cola"),
    ("Refresco Pepsi 600 ml", "Refresco sabor cola botella PET", 13.0, 18.0, 36, "Bebidas y Refresh", "Pepsi"),
    ("Refresco Pepsi 2.5 L", "Refresco sabor cola tamaño familiar", 27.0, 36.0, 18, "Bebidas y Refresh", "Pepsi"),
    ("Refresco Manzanita Sol 600 ml", "Refresco sabor manzana botella PET", 13.0, 18.0, 24, "Bebidas y Refresh", "Pepsi"),
    ("Refresco Mirinda Naranja 600 ml", "Refresco sabor naranja botella PET", 13.0, 18.0, 20, "Bebidas y Refresh", "Pepsi"),
    ("Refresco 7UP 600 ml", "Refresco sabor lima-limón botella PET", 13.0, 18.0, 20, "Bebidas y Refresh", "Pepsi"),
    ("Jugo Jumex Mango 335 ml Lata", "Néctar de mango en lata", 12.0, 17.0, 24, "Jugos y Néctares", "Jumex"),
    ("Jugo Jumex Durazno 335 ml Lata", "Néctar de durazno en lata", 12.0, 17.0, 24, "Jugos y Néctares", "Jumex"),
    ("Jugo Jumex Manzana 1 L Tetra Pak", "Jugo clarificado de manzana en caja", 21.0, 29.0, 15, "Jugos y Néctares", "Jumex"),
    ("Jugo Boing Mango 500 ml", "Bebida con pulpa de mango en envase Tetra Pak", 12.5, 17.0, 30, "Jugos y Néctares", "Boing"),
    ("Jugo Boing Guayaba 500 ml", "Bebida con pulpa de guayaba en envase Tetra Pak", 12.5, 17.0, 30, "Jugos y Néctares", "Boing"),
    ("Jugo Boing Uva 250 ml", "Bebida sabor uva presentación escolar", 8.0, 12.0, 36, "Jugos y Néctares", "Boing"),
    ("Agua Bonafont 1 L", "Agua natural purificada botella PET", 10.5, 15.0, 36, "Aguas Purificadas y Minerales", "Bonafont"),
    ("Agua Bonafont 1.5 L", "Agua natural purificada botella familiar", 13.0, 18.0, 24, "Aguas Purificadas y Minerales", "Bonafont"),
    ("Agua Mineral Ciel 600 ml", "Agua mineralizada con gas botella PET", 11.0, 16.0, 24, "Aguas Purificadas y Minerales", "Coca-Cola"),
    ("Suero Electrolit Fresa 625 ml", "Solución rehidratante oral sabor fresa", 18.5, 25.0, 24, "Bebidas Isotónicas y Energéticas", "Electrolit"),
    ("Suero Electrolit Coco 625 ml", "Solución rehidratante oral sabor coco", 18.5, 25.0, 24, "Bebidas Isotónicas y Energéticas", "Electrolit"),

    # --- BOTANAS, GALLETAS Y CACAHUATES (28) ---
    ("Papas Sabritas Original 45 g", "Papas fritas con sal bolsa individual", 13.5, 18.0, 35, "Botanas y Galletas", "Sabritas"),
    ("Papas Sabritas Adobadas 45 g", "Papas fritas sabor adobo bolsa individual", 13.5, 18.0, 30, "Botanas y Galletas", "Sabritas"),
    ("Ruffles Queso 50 g", "Papas onduladas sabor queso bolsa individual", 13.5, 18.0, 30, "Botanas y Galletas", "Sabritas"),
    ("Doritos Nacho 58 g", "Totopos de maíz sabor queso y chile", 13.5, 18.0, 35, "Botanas y Galletas", "Sabritas"),
    ("Cheetos Torciditos 52 g", "Fritura de maíz sabor queso y chile", 12.0, 16.0, 35, "Botanas y Galletas", "Sabritas"),
    ("Fritos Sal y Limón 57 g", "Fritura de maíz sabor sal y limón", 12.0, 16.0, 25, "Botanas y Galletas", "Sabritas"),
    ("Tostitos Salsa Verde 65 g", "Totopos de maíz sabor salsa verde", 13.5, 18.0, 25, "Botanas y Galletas", "Sabritas"),
    ("Churrumais con Limón 70 g", "Fritura de maíz sabor limón", 10.5, 14.0, 30, "Botanas y Galletas", "Sabritas"),
    ("Takis Fuego 62 g", "Totopos de maíz enrollados sabor chile y limón", 13.5, 18.0, 36, "Botanas y Galletas", "Barcel"),
    ("Chips Sal Barcel 46 g", "Papas fritas estilo casero con sal", 13.5, 18.0, 24, "Botanas y Galletas", "Barcel"),
    ("Chips Jalapeño Barcel 46 g", "Papas fritas estilo casero sabor jalapeño", 13.5, 18.0, 24, "Botanas y Galletas", "Barcel"),
    ("Runners Fuego 58 g", "Fritura de maíz en forma de auto sabor chile", 12.0, 16.0, 24, "Botanas y Galletas", "Barcel"),
    ("Papas Las Chidas Sal 45 g", "Papas fritas estilo casero con sal", 9.0, 13.0, 30, "Botanas y Galletas", "Las Chidas"),
    ("Papas Las Chidas Adobadas 45 g", "Papas fritas estilo casero sabor adobo", 9.0, 13.0, 30, "Botanas y Galletas", "Las Chidas"),
    ("Papas Las Chidas Jalapeño 45 g", "Papas fritas estilo casero sabor chile jalapeño", 9.0, 13.0, 25, "Botanas y Galletas", "Las Chidas"),
    ("Hot Nuts Original 50 g", "Cacahuates cubiertos enchilados", 11.0, 15.0, 25, "Cacahuates y Semillas", "Barcel"),
    ("Kacang Enchilado 65 g", "Cacahuates estilo japonés sabor chile", 11.5, 16.0, 25, "Cacahuates y Semillas", "Sabritas"),
    ("Galletas Marías Gamesa 170 g", "Galletas dulces tradicionales tubo", 13.0, 18.0, 30, "Botanas y Galletas", "Gamesa"),
    ("Galletas Emperador Chocolate 109 g", "Galletas tipo sándwich relleno sabor chocolate", 13.5, 18.0, 30, "Botanas y Galletas", "Gamesa"),
    ("Galletas Emperador Combinado 109 g", "Galletas tipo sándwich vainilla y chocolate", 13.5, 18.0, 24, "Botanas y Galletas", "Gamesa"),
    ("Galletas Chokis Clásica 84 g", "Galletas con chispas sabor chocolate", 13.5, 18.0, 24, "Botanas y Galletas", "Gamesa"),
    ("Galletas Saladitas Gamesa 186 g", "Galletas saladas horneadas en caja", 15.0, 20.0, 24, "Botanas y Galletas", "Gamesa"),
    ("Galletas Crackets 130 g", "Galletas saladas crujientes", 13.0, 18.0, 20, "Botanas y Galletas", "Gamesa"),
    ("Galletas Arcoiris 75 g", "Galletas con malvavisco y coco", 12.0, 16.0, 24, "Botanas y Galletas", "Gamesa"),
    ("Galletas Príncipe Chocolate 105 g", "Galletas tipo sándwich rellenas de chocolate", 13.5, 18.0, 28, "Botanas y Galletas", "Marinela"),
    ("Galletas Canelitas 120 g", "Galletas crujientes sabor canela", 13.5, 18.0, 24, "Botanas y Galletas", "Marinela"),
    ("Galletas Triki Trakes 85 g", "Galletas con chispas de chocolate", 13.5, 18.0, 24, "Botanas y Galletas", "Marinela"),
    ("Galletas Polvorones 136 g", "Galletas tradicionales sabor naranja y vainilla", 13.5, 18.0, 20, "Botanas y Galletas", "Marinela"),

    # --- PANADERÍA, PAN DULCE Y TORTILLERÍA (20) ---
    ("Pan Blanco Bimbo Grande 680 g", "Pan de caja blanco enriquecido", 36.0, 46.0, 18, "Panadería y Tortillería", "Bimbo"),
    ("Pan Integral Bimbo 680 g", "Pan de caja elaborado con harina integral", 38.0, 48.0, 14, "Panadería y Tortillería", "Bimbo"),
    ("Medias Noches Bimbo 8 pzas", "Pan suave para hot dogs paquete con 8 piezas", 31.0, 40.0, 15, "Panadería y Tortillería", "Bimbo"),
    ("Bimbollos 8 pzas", "Pan para hamburguesa con ajonjolí", 33.0, 42.0, 15, "Panadería y Tortillería", "Bimbo"),
    ("Pan Tostado Clásico Bimbo 210 g", "Rebanadas de pan tostado crujiente", 25.0, 33.0, 16, "Panadería y Tortillería", "Bimbo"),
    ("Mantecadas Vainilla Bimbo 6 pzas", "Panqué individual sabor vainilla", 21.0, 28.0, 20, "Pan Dulce Empaquetado", "Bimbo"),
    ("Donas Azucaradas Bimbo 6 pzas", "Donas espolvoreadas con azúcar", 17.5, 23.0, 20, "Pan Dulce Empaquetado", "Bimbo"),
    ("Donitas Espolvoreadas Bimbo 8 pzas", "Mini donas cubiertas de azúcar glass", 17.5, 23.0, 22, "Pan Dulce Empaquetado", "Bimbo"),
    ("Nito Bimbo 62 g", "Pan dulce relleno y cubierto sabor chocolate", 12.5, 17.0, 24, "Pan Dulce Empaquetado", "Bimbo"),
    ("Roles de Canela Glaseados Bimbo 3 pzas", "Roles de canela con glaseado blanco", 22.0, 29.0, 16, "Pan Dulce Empaquetado", "Bimbo"),
    ("Conchas Bimbo 2 pzas", "Pan dulce tradicional con cobertura de vainilla", 16.0, 22.0, 18, "Pan Dulce Empaquetado", "Bimbo"),
    ("Panqué con Pasas Bimbo 255 g", "Panqué tradicional con pasas", 32.0, 42.0, 12, "Pan Dulce Empaquetado", "Bimbo"),
    ("Gansito Marinela 50 g", "Pastelito relleno de crema y mermelada de fresa", 12.5, 17.0, 30, "Pan Dulce Empaquetado", "Marinela"),
    ("Pingüinos Marinela 2 pzas", "Pastelitos de chocolate rellenos de crema", 15.5, 21.0, 24, "Pan Dulce Empaquetado", "Marinela"),
    ("Chocorroles Marinela 2 pzas", "Rollos de pastel sabor piña cubiertos de chocolate", 15.5, 21.0, 24, "Pan Dulce Empaquetado", "Marinela"),
    ("Submarinos Fresa Marinela 3 pzas", "Pastelitos esponjosos rellenos de fresa", 15.5, 21.0, 20, "Pan Dulce Empaquetado", "Marinela"),
    ("Barritas Fresa Marinela 2 pzas", "Galleta suave rellena de mermelada de fresa", 11.5, 15.0, 25, "Pan Dulce Empaquetado", "Marinela"),
    ("Tortillinas Tía Rosa 12 pzas", "Tortillas de harina de trigo", 18.0, 24.0, 24, "Panadería y Tortillería", "Bimbo"),
    ("Tostadas Milpa Real Onduladas 360 g", "Tostadas de maíz amarillo crujientes", 25.0, 33.0, 18, "Tostadas y Totopos", "Bimbo"),
    ("Totopos Milpa Real 280 g", "Totopos de maíz fritos para chilaquiles", 22.0, 29.0, 15, "Tostadas y Totopos", "Bimbo"),

    # --- LÁCTEOS, QUESOS Y YOGURES (20) ---
    ("Leche Lala Entera 1 L Tetra Pak", "Leche entera ultrapasteurizada adicionada con vitaminas", 22.5, 28.0, 36, "Lácteos y Derivados", "Lala"),
    ("Leche Lala Deslactosada 1 L", "Leche deslactosada fácil digestión", 24.0, 30.0, 30, "Leches Especiales y Vegetales", "Lala"),
    ("Leche Lala Light 1 L", "Leche baja en grasa ultrapasteurizada", 23.0, 29.0, 20, "Leches Especiales y Vegetales", "Lala"),
    ("Leche Alpura Clásica 1 L", "Leche entera ultrapasteurizada", 22.5, 28.0, 36, "Lácteos y Derivados", "Alpura"),
    ("Leche Alpura Deslactosada 1 L", "Leche deslactosada ultrapasteurizada", 24.0, 30.0, 24, "Leches Especiales y Vegetales", "Alpura"),
    ("Media Crema Lala 250 ml", "Crema de leche ultrapasteurizada en cajita", 14.5, 19.0, 24, "Quesos y Cremas", "Lala"),
    ("Crema Ácida Alpura 200 ml", "Crema entera acidificada en vaso", 15.0, 20.0, 20, "Quesos y Cremas", "Alpura"),
    ("Crema Lala 450 ml", "Crema entera fresca en bote", 27.0, 35.0, 16, "Quesos y Cremas", "Lala"),
    ("Queso Panela Lala 400 g", "Queso fresco tipo panela", 46.0, 58.0, 12, "Quesos y Cremas", "Lala"),
    ("Queso Oaxaca Lala 400 g", "Queso hebra tipo Oaxaca", 52.0, 65.0, 12, "Quesos y Cremas", "Lala"),
    ("Queso Manchego Rebanado Lala 200 g", "Queso tipo manchego en rebanadas", 34.0, 44.0, 14, "Quesos y Cremas", "Lala"),
    ("Queso Tipo Americano Lala 144 g", "Rebanadas de queso amarillo para sándwich", 18.0, 24.0, 20, "Quesos y Cremas", "Lala"),
    ("Mantequilla Alpura sin Sal 90 g", "Barra de mantequilla pura de leche de vaca", 19.0, 25.0, 16, "Lácteos y Derivados", "Alpura"),
    ("Yogurt Bebible Yoplait Fresa 220 g", "Yogurt para beber sabor fresa", 11.5, 16.0, 24, "Yogures y Postres Fríos", "Yoplait"),
    ("Yogurt Bebible Yoplait Durazno 220 g", "Yogurt para beber sabor durazno", 11.5, 16.0, 24, "Yogures y Postres Fríos", "Yoplait"),
    ("Yogurt Lala Fresa 1 kg", "Yogurt batido sabor fresa bote familiar", 34.0, 44.0, 10, "Yogures y Postres Fríos", "Lala"),
    ("Gelatina Yoplait Fresa 120 g", "Postre de gelatina sabor fresa", 8.5, 12.0, 24, "Yogures y Postres Fríos", "Yoplait"),
    ("Flan Napolitano Lala 100 g", "Flan sabor vainilla con caramelo", 10.0, 14.0, 18, "Yogures y Postres Fríos", "Lala"),
    ("Leche Evaporada Carnation Clavel 360 g", "Leche parcialmente descremada evaporada", 17.5, 23.0, 24, "Leches Especiales y Vegetales", "Nescafé"),
    ("Leche Condensada La Lechera 387 g", "Leche condensada azucarada en lata", 22.0, 29.0, 24, "Leches Especiales y Vegetales", "Nescafé"),

    # --- CARNES FRÍAS Y EMBUTIDOS (12) ---
    ("Jamón de Pierna FUD 250 g", "Jamón de pierna de cerdo rebanado", 34.0, 44.0, 16, "Carnes Frías y Embutidos", "FUD"),
    ("Jamón de Pavo Virginia FUD 290 g", "Jamón cocido de pavo paquete familiar", 35.0, 45.0, 18, "Carnes Frías y Embutidos", "FUD"),
    ("Jamón de Pavo San Rafael 250 g", "Jamón tipo virginia de pavo", 36.0, 46.0, 15, "Carnes Frías y Embutidos", "San Rafael"),
    ("Salchicha de Pavo FUD 500 g", "Salchichas de pavo paquete con 10 piezas", 32.0, 42.0, 20, "Carnes Frías y Embutidos", "FUD"),
    ("Salchicha para Hot Dog FUD 500 g", "Salchichas de cerdo y ave", 30.0, 39.0, 18, "Carnes Frías y Embutidos", "FUD"),
    ("Salchicha de Pavo San Rafael 500 g", "Salchichas de pavo seleccionadas", 36.0, 46.0, 14, "Carnes Frías y Embutidos", "San Rafael"),
    ("Tocino Ahumado FUD 250 g", "Tiras de tocino de cerdo ahumado", 42.0, 54.0, 12, "Carnes Frías y Embutidos", "FUD"),
    ("Chorizo de Cerdo FUD 200 g", "Chorizo estilo ranchero", 21.0, 28.0, 16, "Carnes Frías y Embutidos", "FUD"),
    ("Pechuga de Pavo San Rafael 250 g", "Rebanadas finas de pechuga de pavo", 45.0, 58.0, 12, "Carnes Frías y Embutidos", "San Rafael"),
    ("Salchicha Coctelera FUD 330 g", "Mini salchichas de pavo para botana", 26.0, 34.0, 14, "Carnes Frías y Embutidos", "FUD"),
    ("Mortadela FUD 250 g", "Mortadela de cerdo y ave rebanada", 22.0, 29.0, 12, "Carnes Frías y Embutidos", "FUD"),
    ("Queso de Puerco FUD 250 g", "Embutido tradicional rebanado", 28.0, 36.0, 10, "Carnes Frías y Embutidos", "FUD"),

    # --- HIELO Y HELADOS (10) ---
    ("Bolsa de Hielo Purificado 5 kg", "Cubos de hielo purificado para bebidas", 16.0, 25.0, 20, "Hielo y Helados", "Bonafont"),
    ("Paleta Magnum Almendras 100 ml", "Helado de vainilla cubierto de chocolate con almendras", 28.0, 38.0, 18, "Hielo y Helados", "Holanda"),
    ("Paleta Magnum Clásica 100 ml", "Helado de vainilla con cobertura de chocolate con leche", 27.0, 36.0, 18, "Hielo y Helados", "Holanda"),
    ("Cono Cornetto Clásico 120 ml", "Cono de galleta con helado de vainilla y nuez", 22.0, 30.0, 20, "Hielo y Helados", "Holanda"),
    ("Mordisko Holanda 105 ml", "Sándwich de galleta de chocolate con helado de vainilla", 18.0, 25.0, 24, "Hielo y Helados", "Holanda"),
    ("Paleta Solero Limón 75 ml", "Paleta helada refrescante sabor limón", 14.0, 20.0, 24, "Hielo y Helados", "Holanda"),
    ("Paleta Chemisse Fresa 70 ml", "Paleta de agua y leche sabor fresa", 12.0, 17.0, 24, "Hielo y Helados", "Holanda"),
    ("Helado Napolitano Holanda 1 L", "Bote de helado sabores fresa, vainilla y chocolate", 48.0, 65.0, 10, "Hielo y Helados", "Holanda"),
    ("Helado Vainilla Holanda 1 L", "Bote de helado cremoso sabor vainilla", 48.0, 65.0, 8, "Hielo y Helados", "Holanda"),
    ("Paleta Pelon Pelo Rico Helada 75 ml", "Paleta de hielo sabor tamarindo enchilado", 15.0, 21.0, 20, "Hielo y Helados", "Holanda"),

    # --- ABARROTES, GRANOS, ACEITES Y PASTAS (30) ---
    ("Aceite Vegetal Nutrioli 850 ml", "Aceite puro de soya botella PET", 36.0, 46.0, 24, "Aceites y Mantecas", "Nutrioli"),
    ("Aceite Vegetal 1-2-3 1 L", "Aceite comestible puro de girasol y canola", 34.0, 44.0, 30, "Aceites y Mantecas", "1-2-3"),
    ("Aceite Vegetal 1-2-3 500 ml", "Aceite comestible presentación mediana", 19.0, 25.0, 24, "Aceites y Mantecas", "1-2-3"),
    ("Arroz Súper Extra Verde Valle 900 g", "Arroz blanco grano largo seleccionado", 24.0, 32.0, 25, "Abarrotes", "Verde Valle"),
    ("Frijol Negro Querétaro Verde Valle 900 g", "Frijol negro limpio en bolsa", 32.0, 42.0, 25, "Abarrotes", "Verde Valle"),
    ("Frijol Peruano Verde Valle 900 g", "Frijol amarillo claro seleccionado", 36.0, 46.0, 20, "Abarrotes", "Verde Valle"),
    ("Lentejas Verde Valle 500 g", "Lentejas limpias ricas en hierro", 19.0, 25.0, 18, "Abarrotes", "Verde Valle"),
    ("Avena en Hojuelas Verde Valle 400 g", "Hojuelas de avena natural", 16.0, 22.0, 20, "Cereales y Avena", "Verde Valle"),
    ("Sopa Espagueti La Moderna 200 g", "Pasta de sémola de trigo para espagueti", 8.5, 12.0, 40, "Pastas y Sopas", "La Moderna"),
    ("Sopa Fideo Fino La Moderna 200 g", "Pasta corta de fideo para sopa caldosa", 8.0, 11.0, 40, "Pastas y Sopas", "La Moderna"),
    ("Sopa Codito No. 2 La Moderna 200 g", "Pasta de codito mediano", 8.0, 11.0, 36, "Pastas y Sopas", "La Moderna"),
    ("Sopa Letras La Moderna 200 g", "Pasta en forma de letras para niños", 8.0, 11.0, 30, "Pastas y Sopas", "La Moderna"),
    ("Sopa Munición La Moderna 200 g", "Pasta pequeña tipo munición", 8.0, 11.0, 30, "Pastas y Sopas", "La Moderna"),
    ("Harina de Trigo La Moderna 1 kg", "Harina de trigo blanca todo uso", 18.5, 25.0, 20, "Harinas y Repostería", "La Moderna"),
    ("Harina para Hot Cakes Gamesa 500 g", "Harina preparada para hot cakes esponjosos", 21.0, 28.0, 18, "Harinas y Repostería", "Gamesa"),
    ("Sal Refinada La Fina 1 kg", "Sal yodada fluorurada en bolsa", 13.0, 18.0, 24, "Condimentos y Especias", "La Costeña"),
    ("Azúcar Estándar Bolsa 1 kg", "Azúcar de caña estándar", 24.0, 32.0, 30, "Café, Té y Endulzantes", "Verde Valle"),
    ("Café Soluble Nescafé Clásico 120 g", "Café 100% puro soluble en frasco de vidrio", 62.0, 78.0, 18, "Café, Té y Endulzantes", "Nescafé"),
    ("Café Soluble Nescafé Clásico 42 g", "Café soluble frasco chico", 26.0, 34.0, 24, "Café, Té y Endulzantes", "Nescafé"),
    ("Café Nescafé Dolca 80 g", "Café soluble mezclado con caramelo", 38.0, 48.0, 18, "Café, Té y Endulzantes", "Nescafé"),
    ("Chocolate en Polvo Choco Milk 350 g", "Alimento en polvo fortificado sabor chocolate", 34.0, 44.0, 18, "Chocolates y Polvos para Leche", "Nescafé"),
    ("Chocolate Abuelita 6 Tablillas 540 g", "Chocolate tradicional para mesa", 58.0, 74.0, 14, "Chocolates y Polvos para Leche", "Nescafé"),
    ("Cereal Zucaritas Kellogg's 260 g", "Hojuelas de maíz escarchadas con azúcar", 34.0, 44.0, 16, "Cereales y Avena", "Kellogg's"),
    ("Cereal Choco Krispis Kellogg's 290 g", "Arroz inflado sabor chocolate", 36.0, 46.0, 16, "Cereales y Avena", "Kellogg's"),
    ("Cereal Corn Flakes Kellogg's 220 g", "Hojuelas de maíz tostado", 28.0, 36.0, 16, "Cereales y Avena", "Kellogg's"),
    ("Cereal Froot Loops Kellogg's 210 g", "Aros de cereal sabor frutas", 34.0, 44.0, 14, "Cereales y Avena", "Kellogg's"),
    ("Consomé de Pollo Knorr 8 Cubos", "Sazonador en cubos sabor pollo", 13.0, 18.0, 30, "Condimentos y Especias", "Knorr"),
    ("Consomé de Pollo Knorr Frasco 225 g", "Sazonador granulado sabor pollo", 29.0, 38.0, 18, "Condimentos y Especias", "Knorr"),
    ("Jugo Sazonador Maggi 100 ml", "Salsa líquida concentrada para carnes y botanas", 19.0, 25.0, 20, "Condimentos y Especias", "Maggi"),
    ("Huevo Blanco Cartón 30 Piezas", "Huevo fresco de gallina seleccionado", 74.0, 92.0, 15, "Huevo y Granel", "Verde Valle"),

    # --- ENLATADOS, CHILES, SALSAS Y SOPAS INSTANTÁNEAS (28) ---
    ("Chiles Jalapeños Enteros La Costeña 220 g", "Chiles jalapeños en escabeche en lata", 12.5, 17.0, 30, "Chiles y Conservas", "La Costeña"),
    ("Chiles Jalapeños en Rajas La Costeña 220 g", "Rajas de chile jalapeño en escabeche", 12.5, 17.0, 30, "Chiles y Conservas", "La Costeña"),
    ("Chiles Chipotles Adobados La Costeña 220 g", "Chiles chipotles en salsa de adobo", 17.5, 23.0, 24, "Chiles y Conservas", "La Costeña"),
    ("Frijoles Negros Refritos La Costeña 440 g", "Frijoles negros refritos en bolsa pouch", 15.5, 21.0, 28, "Comida Preparada y Enlatados", "La Costeña"),
    ("Frijoles Bayos Refritos La Costeña 440 g", "Frijoles bayos refritos listos para calentar", 15.5, 21.0, 24, "Comida Preparada y Enlatados", "La Costeña"),
    ("Frijoles Negros Enteros La Costeña 560 g", "Frijoles negros cocidos en lata", 16.5, 22.0, 20, "Comida Preparada y Enlatados", "La Costeña"),
    ("Elote Dorado en Grano La Costeña 220 g", "Granos de elote amarillo dulce en lata", 13.5, 18.0, 24, "Chiles y Conservas", "La Costeña"),
    ("Verduras Mixtas La Costeña 215 g", "Zanahoria, chícharo y papa en lata", 13.0, 18.0, 20, "Chiles y Conservas", "La Costeña"),
    ("Puré de Tomate Condimentado La Costeña 210 g", "Puré de tomate listo para guisar", 8.5, 12.0, 35, "Purés y Concentrados de Tomate", "La Costeña"),
    ("Puré de Tomate Herdez 210 g", "Puré de tomate natural en envase Tetra Pak", 8.5, 12.0, 30, "Purés y Concentrados de Tomate", "Herdez"),
    ("Salsa Verde Herdez 210 g", "Salsa verde casera de tomatillo en lata", 12.0, 16.0, 24, "Salsas y Aderezos", "Herdez"),
    ("Salsa Casera Roja Herdez 210 g", "Salsa roja estilo molcajete en lata", 12.0, 16.0, 24, "Salsas y Aderezos", "Herdez"),
    ("Guacamole Salsa Herdez 240 g", "Salsa verde cremosa estilo guacamole", 18.0, 24.0, 18, "Salsas y Aderezos", "Herdez"),
    ("Champiñones Rebanados Herdez 186 g", "Champiñones frescos rebanados en lata", 18.5, 24.0, 18, "Chiles y Conservas", "Herdez"),
    ("Mayonesa McCormick con Limón 190 g", "Mayonesa con jugo de limones frasco chico", 22.0, 29.0, 24, "Salsas y Aderezos", "McCormick"),
    ("Mayonesa McCormick con Limón 390 g", "Mayonesa con jugo de limones frasco mediano", 38.0, 48.0, 20, "Salsas y Aderezos", "McCormick"),
    ("Mostaza McCormick 210 g", "Mostaza preparada amarilla", 15.0, 20.0, 18, "Salsas y Aderezos", "McCormick"),
    ("Cátsup La Costeña 320 g", "Salsa de tomate tipo cátsup botella", 16.5, 22.0, 24, "Salsas y Aderezos", "La Costeña"),
    ("Salsa Picante Valentina Etiqueta Amarilla 370 ml", "Salsa picante tradicional para botanas", 14.0, 19.0, 30, "Salsas y Aderezos", "Valentina"),
    ("Salsa Picante Valentina Muy Picante 370 ml", "Salsa picante etiqueta negra", 15.0, 20.0, 20, "Salsas y Aderezos", "Valentina"),
    ("Mermelada de Fresa McCormick 270 g", "Mermelada elaborada con fresas seleccionadas", 25.0, 33.0, 16, "Mermeladas y Untables", "McCormick"),
    ("Atún Dolores en Agua 130 g", "Lomo de atún aleta amarilla en agua", 16.5, 22.0, 36, "Comida Preparada y Enlatados", "Dolores"),
    ("Atún Dolores en Aceite 130 g", "Lomo de atún aleta amarilla en aceite", 16.5, 22.0, 36, "Comida Preparada y Enlatados", "Dolores"),
    ("Ensalada de Atún con Verduras Dolores 135 g", "Atún preparado listo para comer", 19.0, 25.0, 20, "Comida Preparada y Enlatados", "Dolores"),
    ("Sopa Instantánea Maruchan Pollo 64 g", "Sopa instantánea en vaso sabor pollo", 12.5, 17.0, 40, "Comida Preparada y Enlatados", "Maruchan"),
    ("Sopa Instantánea Maruchan Camarón con Limón y Habanero 64 g", "Sopa instantánea en vaso picante", 12.5, 17.0, 40, "Comida Preparada y Enlatados", "Maruchan"),
    ("Sopa Instantánea Maruchan Res 64 g", "Sopa instantánea en vaso sabor carne de res", 12.5, 17.0, 24, "Comida Preparada y Enlatados", "Maruchan"),
    ("Sopa Instantánea Maruchan Queso 64 g", "Sopa instantánea en vaso sabor queso", 12.5, 17.0, 20, "Comida Preparada y Enlatados", "Maruchan"),

    # --- LIMPIEZA DEL HOGAR, ROPA, TRASTES Y PAPEL (28) ---
    ("Detergente en Polvo Roma 1 kg", "Detergente biodegradable multiusos en bolsa", 32.0, 41.0, 24, "Limpieza del Hogar", "Roma"),
    ("Detergente en Polvo Roma 500 g", "Detergente biodegradable bolsa mediana", 17.5, 23.0, 24, "Limpieza del Hogar", "Roma"),
    ("Detergente en Polvo Foca 1 kg", "Detergente biológico multiusos", 33.0, 42.0, 20, "Limpieza del Hogar", "Foca"),
    ("Detergente Ariel Doble Poder 800 g", "Detergente en polvo para ropa blanca y de color", 34.0, 44.0, 20, "Limpieza del Hogar", "Ariel"),
    ("Detergente Ace Limpieza Completa 800 g", "Detergente en polvo aroma fresco", 31.0, 40.0, 18, "Limpieza del Hogar", "Ace"),
    ("Jabón de Lavandería Zote Blanco 400 g", "Barra de jabón puro para lavar ropa", 18.0, 24.0, 24, "Suavizantes y Cuidado de Ropa", "Zote"),
    ("Jabón de Lavandería Zote Rosa 400 g", "Barra de jabón tradicional rosa", 18.0, 24.0, 24, "Suavizantes y Cuidado de Ropa", "Zote"),
    ("Suavizante Ensueño Max Primavera 850 ml", "Suavizante de telas libre enjuague", 21.0, 28.0, 20, "Suavizantes y Cuidado de Ropa", "Ensueño"),
    ("Blanqueador Cloralex El Rendidor 950 ml", "Cloro líquido desinfectante multiusos", 14.5, 19.0, 30, "Limpieza del Hogar", "Cloralex"),
    ("Blanqueador Cloralex 2 L", "Cloro líquido desinfectante botella grande", 26.0, 34.0, 18, "Limpieza del Hogar", "Cloralex"),
    ("Limpiador Multiusos Pinol El Original 828 ml", "Limpiador líquido desinfectante aroma pino", 18.5, 24.0, 24, "Limpieza del Hogar", "Pinol"),
    ("Limpiador Pinol Aromas Floral 828 ml", "Limpiador multiusos aroma floral", 17.5, 23.0, 20, "Limpieza del Hogar", "Pinol"),
    ("Lavatrastes Líquido Salvo Limón 500 ml", "Jabón líquido arrancagrasa para trastes", 22.0, 29.0, 24, "Lavatrastes y Cocina", "Salvo"),
    ("Lavatrastes Líquido Salvo Limón 750 ml", "Jabón líquido concentrado para trastes", 31.0, 40.0, 18, "Lavatrastes y Cocina", "Salvo"),
    ("Fibra Esponja Salvo Doble Uso 1 pza", "Esponja amarilla con fibra verde para trastes", 11.0, 15.0, 24, "Lavatrastes y Cocina", "Salvo"),
    ("Papel Higiénico Pétalo Rendimax 4 Rollos", "Papel sanitario hoja doble suave", 24.0, 32.0, 30, "Papel Higiénico y Servilletas", "Pétalo"),
    ("Papel Higiénico Pétalo Ultra Resistente 4 Rollos", "Papel sanitario resistente con aroma", 26.0, 34.0, 24, "Papel Higiénico y Servilletas", "Pétalo"),
    ("Servilletas Pétalo 220 Hojas", "Servilletas de papel blancas paquete", 22.0, 29.0, 24, "Papel Higiénico y Servilletas", "Pétalo"),
    ("Servilletas Pétalo 100 Hojas", "Servilletas de papel paquete chico", 12.0, 16.0, 30, "Papel Higiénico y Servilletas", "Pétalo"),
    ("Toallas de Cocina Pétalo 1 Rollo", "Rollo de papel absorbente multiusos", 18.0, 24.0, 20, "Papel Higiénico y Servilletas", "Pétalo"),
    ("Pañuelos Desechables Kleenex Cubo 90 Hojas", "Caja de pañuelos faciales suaves", 23.0, 30.0, 18, "Papel Higiénico y Servilletas", "Kleenex"),
    ("Pañuelos Desechables Kleenex Bolsillo 10 pzas", "Paquete individual de pañuelos faciales", 5.5, 8.0, 36, "Papel Higiénico y Servilletas", "Kleenex"),
    ("Escoba de Plástico Tipo Cepillo", "Escoba resistente con bastón metálico", 38.0, 52.0, 10, "Jarciería y Accesorios", "Cloralex"),
    ("Trapeador de Algodón con Bastón", "Mechudo absorbente para pisos", 36.0, 48.0, 10, "Jarciería y Accesorios", "Pinol"),
    ("Recogedor de Plástico con Bastón", "Recogedor de basura de uso rudo", 24.0, 34.0, 10, "Jarciería y Accesorios", "Cloralex"),
    ("Bolsas para Basura Grandes 60x90 cm 10 pzas", "Rollo de bolsas negras resistentes", 18.0, 25.0, 20, "Jarciería y Accesorios", "Cloralex"),
    ("Bolsas para Basura Medianas 50x70 cm 15 pzas", "Rollo de bolsas para bote de cocina", 16.0, 22.0, 20, "Jarciería y Accesorios", "Cloralex"),
    ("Veladora de Vaso Blanco Lisa", "Veladora de parafina en vaso de vidrio", 14.0, 20.0, 24, "Veladoras e Iluminación", "La Corona"),

    # --- HIGIENE PERSONAL, BEBÉS Y CUIDADO FEMENINO (22) ---
    ("Jabón Corporal Palmolive Naturals Oliva 120 g", "Jabón de tocador humectante", 13.5, 18.0, 30, "Higiene y Cuidado Personal", "Palmolive"),
    ("Jabón Corporal Palmolive Neutro Balance 120 g", "Jabón de tocador hipoalergénico", 14.0, 19.0, 24, "Higiene y Cuidado Personal", "Palmolive"),
    ("Shampoo Palmolive Optims 2 en 1 400 ml", "Shampoo y acondicionador uso diario", 34.0, 45.0, 16, "Higiene y Cuidado Personal", "Palmolive"),
    ("Pasta Dental Colgate Triple Acción 75 ml", "Crema dental con flúor protección anticaries", 18.5, 25.0, 30, "Cuidado Bucal", "Colgate"),
    ("Pasta Dental Colgate Total 12 75 ml", "Crema dental protección completa", 28.0, 37.0, 20, "Cuidado Bucal", "Colgate"),
    ("Cepillo Dental Colgate Premier Clean 1 pza", "Cepillo de dientes cerdas medias", 12.0, 17.0, 24, "Cuidado Bucal", "Colgate"),
    ("Desodorante Barra Speed Stick 50 g", "Desodorante antitranspirante para hombre", 32.0, 42.0, 18, "Afeitado y Cuidado Masculino", "Colgate"),
    ("Desodorante Roll-On Lady Speed Stick 50 g", "Desodorante antitranspirante para mujer", 28.0, 37.0, 18, "Higiene y Cuidado Personal", "Colgate"),
    ("Rastrillos Desechables 2 Hojas Paquete 2 pzas", "Rastrillos con banda lubricante", 16.0, 22.0, 24, "Afeitado y Cuidado Masculino", "Colgate"),
    ("Toallas Femeninas Kotex Nocturna con Alas 10 pzas", "Toallas sanitarias absorción nocturna", 22.0, 29.0, 20, "Protección Femenina", "Kotex"),
    ("Toallas Femeninas Kotex Regular con Alas 10 pzas", "Toallas sanitarias flujo moderado", 19.0, 25.0, 24, "Protección Femenina", "Kotex"),
    ("Pantiprotectores Kotex Diarios 20 pzas", "Protectores diarios respirables", 18.0, 24.0, 20, "Protección Femenina", "Kotex"),
    ("Pañales Huggies All Around Etapa 4 14 pzas", "Pañales desechables para bebé 9 a 12.5 kg", 58.0, 74.0, 14, "Bebés y Maternidad", "Huggies"),
    ("Pañales Huggies All Around Etapa 5 14 pzas", "Pañales desechables para bebé 11 a 14.5 kg", 62.0, 79.0, 14, "Bebés y Maternidad", "Huggies"),
    ("Toallitas Húmedas Huggies Clásicas 80 pzas", "Toallitas limpiadoras suaves sin alcohol", 26.0, 34.0, 20, "Bebés y Maternidad", "Huggies"),
    ("Toallitas Húmedas KleenBebé 40 pzas", "Toallitas húmedas paquete bolsillo", 16.0, 22.0, 20, "Bebés y Maternidad", "Kleenex"),
    ("Plato Pastelero Desechable Paquete 20 pzas", "Platos desechables blancos medianos", 14.0, 20.0, 20, "Desechables y Empaques", "Pétalo"),
    ("Vaso Desechable No. 10 Paquete 25 pzas", "Vasos de plástico transparente", 14.0, 20.0, 24, "Desechables y Empaques", "Pétalo"),
    ("Papel Aluminio Rollo 7.6 m", "Rollo de papel aluminio multiusos para cocina", 18.0, 25.0, 18, "Desechables y Empaques", "Reynolds"),
    ("Alimento para Perro Pedigree Sobre Res 100 g", "Alimento húmedo en sobre para perro adulto", 10.5, 15.0, 36, "Mascotas", "Pedigree"),
    ("Alimento para Perro Pedigree Sobre Pollo 100 g", "Alimento húmedo en sobre sabor pollo", 10.5, 15.0, 36, "Mascotas", "Pedigree"),
    ("Croquetas Pedigree Adulto 1 kg", "Alimento seco completo para perro adulto", 46.0, 60.0, 14, "Mascotas", "Pedigree"),

    # --- BOTIQUÍN BÁSICO, PILAS/FOCOS, CERVEZA Y DULCES (33) ---
    ("Tempra 500 mg Caja con 20 Tabletas", "Paracetamol analgésico y antipirético de venta libre", 38.0, 52.0, 15, "Farmacia y Botiquín", "Tempra"),
    ("Tempra 500 mg Cartera 10 Tabletas", "Paracetamol para dolor de cabeza y fiebre", 21.0, 29.0, 20, "Farmacia y Botiquín", "Tempra"),
    ("Pepto-Bismol Suspensión 118 ml", "Alivio para malestar estomacal, acidez y diarrea", 48.0, 64.0, 12, "Farmacia y Botiquín", "Tempra"),
    ("Pepto-Bismol 8 Tabletas Masticables", "Tabletas para malestar estomacal e indigestión", 26.0, 35.0, 18, "Farmacia y Botiquín", "Tempra"),
    ("Sal de Uvas Picot 10 Sobres", "Antiácido efervescente para agruras e indigestión", 24.0, 33.0, 20, "Farmacia y Botiquín", "Tempra"),
    ("Alka-Seltzer 12 Tabletas Efervescentes", "Antiácido y analgésico efervescente", 28.0, 38.0, 18, "Farmacia y Botiquín", "Tempra"),
    ("Curitas Banditas Adhesivas Caja 10 pzas", "Vendas adhesivas estériles para cortadas leves", 12.0, 18.0, 24, "Farmacia y Botiquín", "Tempra"),
    ("Alcohol Etílico Desnaturalizado 250 ml", "Antiséptico de uso externo para botiquín", 16.0, 23.0, 16, "Farmacia y Botiquín", "Tempra"),
    ("Pilas Alcalinas Duracell AA Paquete 2 pzas", "Baterías alcalinas de larga duración tamaño AA", 34.0, 45.0, 20, "Ferretería y Eléctrico", "Duracell"),
    ("Pilas Alcalinas Duracell AAA Paquete 2 pzas", "Baterías alcalinas de larga duración tamaño AAA", 34.0, 45.0, 20, "Ferretería y Eléctrico", "Duracell"),
    ("Pilas Alcalinas Duracell AA Paquete 4 pzas", "Paquete familiar de 4 baterías AA", 58.0, 75.0, 14, "Ferretería y Eléctrico", "Duracell"),
    ("Foco LED Luz Blanca 9W", "Foco ahorrador LED rosca estándar E27", 22.0, 32.0, 20, "Ferretería y Eléctrico", "Duracell"),
    ("Foco LED Luz Cálida 9W", "Foco ahorrador LED luz cálida", 22.0, 32.0, 16, "Ferretería y Eléctrico", "Duracell"),
    ("Cinta Aislante Negra 18 m", "Cinta eléctrica de PVC aislante", 12.0, 18.0, 18, "Ferretería y Eléctrico", "Duracell"),
    ("Pegamento Instantáneo 3 g", "Adhesivo líquido de secado rápido", 14.0, 20.0, 20, "Ferretería y Eléctrico", "Duracell"),
    ("Insecticida Aerosol Casa y Jardín 400 ml", "Aerosol contra mosquitos, moscas y cucarachas", 46.0, 60.0, 14, "Insecticidas y Control de Plagas", "Cloralex"),
    ("Cerveza Corona Extra Lata 355 ml", "Cerveza clara tipo pilsner en lata", 15.5, 21.0, 48, "Cervezas", "Grupo Modelo"),
    ("Cerveza Corona Extra Botella 355 ml", "Cerveza clara botella de vidrio no retornable", 16.5, 22.0, 48, "Cervezas", "Grupo Modelo"),
    ("Cerveza Corona Mega 1.2 L Retornable", "Cerveza clara presentación caguama retornable", 33.0, 44.0, 24, "Cervezas", "Grupo Modelo"),
    ("Cerveza Victoria Lata 355 ml", "Cerveza tipo vienna en lata", 15.5, 21.0, 48, "Cervezas", "Grupo Modelo"),
    ("Cerveza Victoria Mega 1.2 L Retornable", "Cerveza oscura presentación caguama", 33.0, 44.0, 24, "Cervezas", "Grupo Modelo"),
    ("Cerveza Modelo Especial Lata 355 ml", "Cerveza clara premium en lata", 17.5, 24.0, 36, "Cervezas", "Grupo Modelo"),
    ("Six Pack Cerveza Corona Lata 355 ml", "Paquete con 6 latas de cerveza Corona", 88.0, 115.0, 15, "Cervezas", "Grupo Modelo"),
    ("Chocolate Carlos V 18 g", "Barra de chocolate con leche", 8.0, 12.0, 40, "Dulcería y Confitería", "Nescafé"),
    ("Mazapán De la Rosa 28 g", "Dulce tradicional de cacahuate", 5.5, 8.0, 50, "Dulcería y Confitería", "Barcel"),
    ("Pulparindo Original 14 g", "Dulce de tamarindo natural salado y enchilado", 4.5, 7.0, 50, "Dulcería y Confitería", "Barcel"),
    ("Paleta Payaso Ricolino 45 g", "Malvavisco cubierto de chocolate con gomitas", 12.0, 17.0, 30, "Dulcería y Confitería", "Barcel"),
    ("Panditas Clásicos Ricolino 65 g", "Gomitas dulces sabores frutales", 11.5, 16.0, 30, "Dulcería y Confitería", "Barcel"),
    ("Bubbaloo Fresa Pieza", "Goma de mascar rellena sabor fresa", 1.5, 3.0, 80, "Dulcería y Confitería", "Marinela"),
    ("Chicles Trident Menta 5 Pastillas", "Goma de mascar sin azúcar sabor menta", 4.5, 7.0, 45, "Dulcería y Confitería", "Trident"),
    ("Chicles Trident Hierbabuena 5 Pastillas", "Goma de mascar sin azúcar sabor hierbabuena", 4.5, 7.0, 45, "Dulcería y Confitería", "Trident"),
    ("Chicles Trident Fresa 5 Pastillas", "Goma de mascar sin azúcar sabor fresa", 4.5, 7.0, 40, "Dulcería y Confitería", "Trident"),
    ("Encendedor Desechable de Gas", "Encendedor de bolsillo flama ajustable", 7.0, 12.0, 35, "Tabaco y Encendedores", "La Corona")
]

def generar_ean13(indice: int) -> str:
    """Genera un código de barras EAN-13 válido con prefijo México 750."""
    base = f"750100{indice:06d}"
    suma = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(base))
    digito_verificador = (10 - (suma % 10)) % 10
    return f"{base}{digito_verificador}"

mapa_proveedores = {m["nombre"]: m["proveedor"] for m in marcas}
mapa_proveedores["Reynolds"] = "Reynolds Consumer Products"

productos = []
for idx, item in enumerate(catalogo_raw, start=1):
    nombre, desc, p_compra, p_venta, stock, cat_nom, marca_nom = item
    productos.append({
        "_id": generar_ean13(idx),
        "nombre": nombre,
        "descripcion": desc,
        "precio_compra": float(p_compra),
        "precio_venta": float(p_venta),
        "inventario": int(stock),
        "categoria_nombre": cat_nom,
        "marca_nombre": marca_nom,
        "proveedor": mapa_proveedores.get(marca_nom, "Proveedor General"),
        "fecha_creacion": "2026-07-22T10:00:00",
        "fecha_actualizacion": "2026-08-05",
        "creado_por": "admin",
        "activo": True
    })

def ejecutar_seed(limpiar_antes: bool = True):
    if limpiar_antes:
        print("Limpiando colecciones anteriores (categorias, marcas, productos)...")
        db.categorias.delete_many({})
        db.marcas.delete_many({})
        db.productos.delete_many({})

    print(f"Insertando {len(categorias)} categorías...")
    for cat in categorias:
        db.categorias.update_one({"nombre": cat["nombre"]}, {"$set": cat}, upsert=True)

    print(f"Insertando {len(marcas)} marcas...")
    for marca in marcas:
        db.marcas.update_one({"nombre": marca["nombre"]}, {"$set": marca}, upsert=True)

    print(f"Insertando {len(productos)} productos...")
    for prod in productos:
        db.productos.update_one({"_id": prod["_id"]}, {"$set": prod}, upsert=True)

    print(f"Listo: {len(categorias)} categorías, {len(marcas)} marcas y {len(productos)} productos cargados en 'puntoventaGCP'.")

if __name__ == "__main__":
    ejecutar_seed(limpiar_antes=True)