/* Catalogue-driven topic filters. Shared by the homepage and regression tests. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.BSBATopics = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const preferred = [
    'Machine Learning', 'Data Science', 'AI & LLM', 'Algorithms & Data Structures',
    'Python Development', 'Python Performance', 'Software Engineering',
    'Software Testing', 'JavaScript Development', 'Web Scraping', 'Version Control', 'Blog', 'Other'
  ];
  const aliases = new Map(preferred.map(topic => [topic.toLowerCase(), topic]));
  for (const [alias, topic] of [
    ['ai', 'AI & LLM'], ['python', 'Python Development'],
    ['algorithms and data structures', 'Algorithms & Data Structures']
  ]) aliases.set(alias, topic);

  const labels = {
    'Algorithms & Data Structures': 'Algorithms & DS',
    'Python Development': 'Python Dev',
    'JavaScript Development': 'JavaScript Dev'
  };
  const badges = {
    'AI & LLM': 'badge-topic-ai',
    'Machine Learning': 'badge-topic-ml',
    'Data Science': 'badge-topic-ds',
    'Python Development': 'badge-topic-python',
    'Python Performance': 'badge-topic-performance',
    'Algorithms & Data Structures': 'badge-topic-algo',
    'Web Scraping': 'badge-topic-web',
    'Version Control': 'badge-topic-vc',
    'Software Engineering': 'badge-topic-engineering',
    'Software Testing': 'badge-topic-testing',
    'JavaScript Development': 'badge-topic-js'
  };

  function normalizeTopic(value) {
    const topic = typeof value === 'string' ? value.trim().replace(/\s+/g, ' ') : '';
    return aliases.get(topic.toLowerCase()) || topic || 'Other';
  }
  function topicKey(value) {
    return normalizeTopic(value).toLowerCase();
  }
  function listTopics(posts) {
    const groups = new Map();
    for (const post of posts) {
      const topic = normalizeTopic(post.topic);
      const key = topicKey(topic);
      if (!groups.has(key)) groups.set(key, { key, title: topic, label: Object.hasOwn(labels, topic) ? labels[topic] : topic, count: 0 });
      groups.get(key).count++;
    }
    return [...groups.values()].sort((a, b) => {
      const x = preferred.indexOf(a.title), y = preferred.indexOf(b.title);
      const rank = k => k === -1 ? preferred.length : k;
      return rank(x) - rank(y) || a.title.localeCompare(b.title);
    });
  }
  function filterPosts(posts, selectedKey = '', query = '') {
    const needle = typeof query === 'string' ? query.trim().toLowerCase() : '';
    return posts.filter(post => {
      if (selectedKey && topicKey(post.topic) !== selectedKey) return false;
      if (!needle) return true;
      return [post.title, post.summary, normalizeTopic(post.topic), ...(Array.isArray(post.tags) ? post.tags : [])]
        .some(value => typeof value === 'string' && value.toLowerCase().includes(needle));
    });
  }
  function badgeClass(topic) {
    const canonical = normalizeTopic(topic);
    return Object.hasOwn(badges, canonical) ? badges[canonical] : 'badge-topic-default';
  }
  return { normalizeTopic, topicKey, listTopics, filterPosts, badgeClass };
});
