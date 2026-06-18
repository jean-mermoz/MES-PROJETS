import { useData } from '../context/DataContext';

export default function ChefsSection() {
  const { chefsData: CHEFS } = useData();
  return (
    <section className="chefs-section">
      <div className="container">
        <div className="section-header reveal">
          <span className="section-label label-mustard">L&apos;Équipe</span>
          <h2 className="section-title">Nos Chefs</h2>
          <p className="section-sub">Des talents passionnés qui font vivre notre gastronomie ivoiro-camerounaise chaque jour</p>
          <div className="accent-line line-mustard" />
        </div>

        <div className="chefs-grid">
          {CHEFS.map((chef, i) => (
            <div className="chef-card reveal" key={i}>
              <div className="chef-img-wrap">
                <img src={chef.img} alt={chef.name} className="chef-img" loading="lazy" />
                <div className="chef-flag">{chef.flag}</div>
              </div>
              <div className="chef-body">
                <div className="chef-role">{chef.role}</div>
                <h3 className="chef-name">{chef.name}</h3>
                <div className="chef-specialty">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" width="13" height="13"><path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3"/><path d="M21 15v7"/></svg>
                  {chef.specialty}
                </div>
                <p className="chef-bio">{chef.bio}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
