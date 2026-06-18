import { useData } from '../context/DataContext';

export default function HotelSection({ onBook }) {
  const { roomsData } = useData();
  return (
    <section className="hotel-section" id="hotel">
      <div className="section-header">
        <span className="section-label label-blue">Notre Hôtel</span>
        <h2 className="section-title title-dark">Chambres &amp; Suites</h2>
        <p className="section-sub sub-dark">
          Prolongez votre soirée dans un hébergement pensé pour votre bien-être — décoration africaine, confort moderne
        </p>
        <div className="accent-line line-blue" />
      </div>

      <div className="rooms-grid">
        {roomsData.map((room, i) => (
          <div className="room-card" key={i}>
            <div className="room-card-img">
              <img src={room.img} alt={room.name} loading="lazy" />
              <div className="room-tag">{room.tag}</div>
            </div>
            <div className="room-card-body">
              <h3>{room.name}</h3>
              <p>{room.desc}</p>
              <div className="amenities">
                {(room.amenities || []).map((a, j) => (
                  <span className="amenity" key={j}>{a}</span>
                ))}
              </div>
              <div className="room-footer">
                <div>
                  <div className="room-price">{room.price}</div>
                  <div className="room-price-sub">{room.sub}</div>
                </div>
                <button className="btn btn-outline-blue" onClick={() => onBook(room.name)}>
                  Réserver
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
