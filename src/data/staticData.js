// Static fallback data used when Firestore is not configured.
// These mirror the original hardcoded values from the site components.

export const chefsData = [
  {
    name: 'Chef Konan Yao',
    role: 'Chef Exécutif',
    specialty: 'Cuisine Ivoirienne Gastronomique',
    bio: "20 ans d'expérience entre Abidjan et Paris. Maître de l'attiéké aux fruits de mer et du kedjenou revisité en version gastronomique.",
    img: 'https://images.unsplash.com/photo-1607631568010-a87245c0daf8?w=500&q=80',
    flag: '🇨🇮',
  },
  {
    name: 'Chef Madeleine Mbarga',
    role: 'Chef Pâtissière',
    specialty: 'Desserts Africains & Fusion',
    bio: 'Formée à Yaoundé et Lyon, elle sublime les saveurs du cacao, de la mangue et du gingembre dans des créations sucrées inédites.',
    img: 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=500&q=80',
    flag: '🇨🇲',
  },
  {
    name: 'Chef Diallo Ibrahim',
    role: 'Chef de Partie',
    specialty: 'Cuisine Camerounaise Traditionnelle',
    bio: "Gardien des recettes ancestrales : ndolé aux crevettes, poulet DG, okok. Chaque plat est une lettre d'amour à la tradition camerounaise.",
    img: 'https://images.unsplash.com/photo-1581299894007-aaa50297cf16?w=500&q=80',
    flag: '🇨🇲',
  },
];

export const testimonialsData = [
  {
    stars: 5,
    text: "Le ndolé aux crevettes de VILLA LTJ est le meilleur que j'aie jamais goûté. La décoration est somptueuse, le service irréprochable. On a ensuite dormi dans la Suite Deluxe — un vrai rêve !",
    name: 'Awa Konaté',
    origin: "Abidjan, Côte d'Ivoire",
    avatar: 'https://i.pravatar.cc/80?img=44',
    hidden: false,
  },
  {
    stars: 5,
    text: "Le poulet DG servi ici rappelle exactement la recette camerounaise de ma mère. Un talent rare ! L'ambiance de la villa, les couleurs, tout est pensé avec goût. Bravo à toute l'équipe !",
    name: 'Emmanuel Biya',
    origin: 'Yaoundé, Cameroun',
    avatar: 'https://i.pravatar.cc/80?img=12',
    hidden: false,
  },
  {
    stars: 5,
    text: 'Nous avons fêté notre anniversaire de mariage à VILLA LTJ — Suite Présidentielle, dîner gastronomique en privé, et des attentions si touchantes. Un lieu hors du commun, on reviendra !',
    name: 'Fatou & Jean-Marc',
    origin: 'Paris, France',
    avatar: 'https://i.pravatar.cc/80?img=28',
    hidden: false,
  },
  {
    stars: 5,
    text: "Service 5 étoiles, cuisine d'exception. Le thiéboudienne était divin et le cadre de la terrasse nous a laissés sans voix. Un havre de paix au cœur d'Abidjan.",
    name: 'Mariama Diallo',
    origin: 'Dakar, Sénégal',
    avatar: 'https://i.pravatar.cc/80?img=5',
    hidden: false,
  },
  {
    stars: 5,
    text: 'Notre équipe a organisé un séminaire ici — accueil impeccable, repas mémorables, chambres luxueuses. La Villa LTJ a dépassé toutes nos attentes professionnelles et gustatives.',
    name: 'Patrice Akoa',
    origin: "Abidjan, Côte d'Ivoire",
    avatar: 'https://i.pravatar.cc/80?img=33',
    hidden: false,
  },
];

export const galleryData = [
  { img: 'https://images.unsplash.com/photo-1567620905732-2d1ec7ab7445?w=600&q=80', alt: 'Plat signature' },
  { img: 'https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=600&q=80', alt: 'Chambre Classique' },
  { img: 'https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=600&q=80', alt: 'Grillades' },
  { img: 'https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?w=600&q=80', alt: 'Suite Deluxe' },
  { img: 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=600&q=80', alt: 'Cuisine camerounaise' },
  { img: 'https://images.unsplash.com/photo-1519741497674-611481863552?w=600&q=80', alt: 'Salle de réception' },
];

export const eventsData = [
  {
    title: 'Mariages & Fiançailles',
    desc: 'Faites de votre jour J un moment inoubliable. Salle privatisée, décoration florale, menu gastronomique personnalisé et service traiteur haut de gamme.',
    img: 'https://images.unsplash.com/photo-1519741497674-611481863552?w=600&q=80',
    cap: "Jusqu'à 200 invités",
  },
  {
    title: 'Anniversaires & Célébrations',
    desc: 'Surprenez vos proches avec une soirée mémorable. Espace privatisé, ambiance musicale, gâteau personnalisé et menu à la carte.',
    img: 'https://images.unsplash.com/photo-1530103862676-de8c9debad1d?w=600&q=80',
    cap: "Jusqu'à 80 invités",
  },
  {
    title: 'Séminaires & Corporate',
    desc: "Organisez vos réunions d'affaires dans un cadre élégant. Salle équipée, vidéoprojecteur, pause-café et déjeuner gastronomique inclus.",
    img: 'https://images.unsplash.com/photo-1511578314322-379afb476865?w=600&q=80',
    cap: "Jusqu'à 50 personnes",
  },
];
