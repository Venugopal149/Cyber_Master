import {launchSimulation} from './simulation-exercises.js';
export function openSimulation({item,section,list}) {
 const topics=['network','phishing','malware','password','incident','system','exfiltration','web','cloud','command'];
 const found=topics.findIndex(topic=>item.title.toLowerCase().includes(topic));
 launchSimulation(section,found<0?0:found,list);
}
