'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const topics = require('../data/topic-filters.js');
const data = JSON.parse(fs.readFileSync(path.join(__dirname,'../data/blogData.json'),'utf8'));

test('all catalogue topics are filterable and every post belongs to exactly one group', () => {
  const groups = topics.listTopics(data);
  assert.equal(groups.reduce((n,g)=>n+g.count,0),data.length);
  assert.equal(new Set(groups.map(g=>g.key)).size,groups.length);
  for (const group of groups) {
    assert.equal(topics.filterPosts(data,group.key).length,group.count);
  }
  for(const post of data) assert.equal(groups.filter(g=>topics.filterPosts([post],g.key).length===1).length,1);
  for (const name of ['Software Engineering','Software Testing','JavaScript Development','Python Performance','Blog']) {
    assert.ok(groups.some(g=>g.title===name), 'missing '+name);
  }
});
test('legacy aliases resolve consistently and retain all matching articles',()=>{
  assert.equal(topics.normalizeTopic('Python'),'Python Development');
  assert.equal(topics.normalizeTopic('AI'),'AI & LLM');
  assert.equal(topics.normalizeTopic('Algorithms and Data Structures'),'Algorithms & Data Structures');
  assert.equal(topics.filterPosts(data,'python development').length,
    data.filter(p=>p.topic==='Python' || p.topic==='Python Development').length);
  assert.equal(topics.filterPosts(data,'ai & llm').length,
    data.filter(p=>p.topic==='AI' || p.topic==='AI & LLM').length);
});
test('Blood articles appear in Software Engineering and topic/search combine',()=>{
  const result=topics.filterPosts(data,'software engineering','blood');
  assert.equal(result.length,4);
  assert.ok(result.every(p=>p.file.startsWith('Blood_Part')));
  assert.equal(topics.filterPosts(data,'software engineering','notarealquery').length,0);
  assert.equal(topics.filterPosts(data,'','software engineering').filter(p=>p.file.startsWith('Blood_Part')).length,4);
  assert.equal(topics.filterPosts(data,'').length,data.length);
});
test('future categories and unknown or missing topics are still reachable',()=>{
  const fixtures=[{title:'Edge computing',summary:null,topic:'Edge Systems'}, {title:'Edge 2',topic:'edge systems'}, {title:'Unlabelled'}, {title:'Special',topic:'constructor'}];
  const groups=topics.listTopics(fixtures);
  assert.ok(groups.some(g=>g.key==='edge systems'&&g.count===2));
  assert.ok(groups.some(g=>g.key==='other'&&g.count===1));
  assert.equal(topics.filterPosts(fixtures,'edge systems','edge').length,2);
  assert.equal(topics.badgeClass('constructor'),'badge-topic-default');
  assert.equal(groups.find(g=>g.key==='constructor').label,'constructor');
  assert.equal(topics.badgeClass('Software Engineering'),'badge-topic-engineering');
});
