import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { DEFAULT_CONTENT, loadContent, saveContent } from '../admin/contentStore';

const SiteContentContext = createContext({
  content: DEFAULT_CONTENT,
  updateContent: async () => {},
});

export const useSiteContent = () => useContext(SiteContentContext).content;
export const useSiteContentUpdater = () => useContext(SiteContentContext).updateContent;

export function SiteContentProvider({ children }) {
  const [content, setContent] = useState(DEFAULT_CONTENT);

  useEffect(() => { loadContent().then(setContent); }, []);

  const updateContent = useCallback(async (newContent) => {
    await saveContent(newContent);
    setContent(newContent);
  }, []);

  return (
    <SiteContentContext.Provider value={{ content, updateContent }}>
      {children}
    </SiteContentContext.Provider>
  );
}
