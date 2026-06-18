import { IconFlame, IconUsers, IconGlobe } from './Icons';
import { useSiteContent } from '../context/SiteContentContext';

const VALUE_ICONS = [<IconFlame key="f"/>, <IconUsers key="u"/>, <IconGlobe key="g"/>];

export default function OurStory() {
  const { story } = useSiteContent();

  return (
    <section className="story-section">
      <div className="story-inner">

        <div className="story-img-wrap">
          <img
            src={story?.imageUrl || 'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=700&q=80'}
            alt="Chef de VILLA LTJ"
            className="story-img"
            loading="eager"
          />
          <div className="story-img-badge">
            <span className="story-badge-num">{story?.experience || '15'}</span>
            <span className="story-badge-txt">ans d&apos;expérience</span>
          </div>
        </div>

        <div className="story-text reveal reveal-d1">
          <span className="section-label label-mustard">{story?.sectionLabel || 'Notre Histoire'}</span>
          <h2 className="section-title story-title">{story?.title || "L'Âme derrière chaque plat"}</h2>
          <div className="accent-line line-mustard" style={{ marginBottom: '28px' }} />

          <p className="story-p">{story?.paragraph1}</p>
          <p className="story-p">{story?.paragraph2}</p>

          <div className="story-values">
            {(story?.values || []).map((v, i) => (
              <div className="story-value" key={i}>
                <span className="story-value-icon">{VALUE_ICONS[i] || VALUE_ICONS[0]}</span>
                <span className="story-value-label">{v.label}</span>
              </div>
            ))}
          </div>
        </div>

      </div>
    </section>
  );
}
