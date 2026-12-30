"use strict";
const $=id=>document.getElementById(id);
let stream=null,recorder=null,reference=null,referenceName="",referenceUrl=null,previewUrl=null,timer=null,epoch=0,busy=false;
function status(s){$("recordStatus").textContent=s;}
function refresh(){
  const allowed=$("rights").checked, recording=recorder?.state==="recording";
  $("record").disabled=!allowed||busy||recording;
  $("stop").disabled=!recording;
  $("file").disabled=!allowed||busy||recording;
  $("saveAudio").disabled=!allowed||!reference||busy||recording;
  $("saveProfile").disabled=!allowed||!reference||!$("name").value.trim()||!$("transcript").value.trim()||!$("script").value.trim()||busy||recording;
}
function release(){clearTimeout(timer);timer=null;stream?.getTracks().forEach(t=>t.stop());stream=null;}
function setReference(blob,name){
  if(referenceUrl)URL.revokeObjectURL(referenceUrl);
  reference=blob;referenceName=name;referenceUrl=URL.createObjectURL(blob);
  $("reference").src=referenceUrl;status("Reference ready for listening. Save it privately.");refresh();
}
function clearReference(){if(referenceUrl)URL.revokeObjectURL(referenceUrl);referenceUrl=null;reference=null;referenceName="";$("reference").removeAttribute("src");$("reference").load();}
function clear(){
  epoch++; if(recorder?.state==="recording")recorder.stop();release();recorder=null;busy=false;
  clearReference();
  if(previewUrl)URL.revokeObjectURL(previewUrl);previewUrl=null;$("preview").removeAttribute("src");$("preview").load();
  for(const k of ["name","transcript","script","file","result"])$(k).value="";
  $("rights").checked=false;status("Session cleared. Previously downloaded files are not deleted.");refresh();
}
function download(blob,name){const url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$("record").onclick=async()=>{
  if(!$("rights").checked||busy)return;
  if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){status("Microphone recording unsupported. Use a local audio file.");return;}
  const ticket=++epoch;busy=true;refresh();status("Requesting microphone permission…");
  try{
    const acquired=await navigator.mediaDevices.getUserMedia({audio:true});
    if(ticket!==epoch||!$("rights").checked){acquired.getTracks().forEach(t=>t.stop());return;}
    stream=acquired;const local=new MediaRecorder(stream);recorder=local;let parts=[];
    local.ondataavailable=e=>{if(e.data.size)parts.push(e.data);};
    local.onerror=()=>{if(ticket!==epoch)return;epoch++;release();recorder=null;busy=false;status("Recording failed.");refresh();};
    local.onstop=()=>{
      if(ticket!==epoch)return;
      release();recorder=null;busy=false;
      const mime=local.mimeType||parts[0]?.type||"application/octet-stream",blob=new Blob(parts,{type:mime});
      if(blob.size&&$("rights").checked){const ext=mime.includes("mp4")?"m4a":mime.includes("ogg")?"ogg":mime.includes("webm")?"webm":"bin";setReference(blob,"reference."+ext);}
      else status("No recording retained.");
      refresh();
    };
    local.start();busy=false;status("Recording… auto-stop at 60 seconds.");refresh();
    timer=setTimeout(()=>{if(local.state==="recording")local.stop();},60000);
  }catch(e){if(ticket===epoch){release();recorder=null;busy=false;status("Microphone unavailable: "+e.message);refresh();}}
};
$("stop").onclick=()=>{if(recorder?.state==="recording")recorder.stop();};
$("rights").onchange=()=>{if(!$("rights").checked){epoch++;if(recorder?.state==="recording")recorder.stop();release();recorder=null;busy=false;clearReference();$("file").value="";status("Permission withdrawn; reference cleared.");}else status("Ready for local recording or file selection.");refresh();};
$("file").onchange=()=>{const f=$("file").files[0];if(f&&$("rights").checked){if(f.size>50*1024*1024){status("Choose an audio file below 50 MiB.");return;}setReference(f,f.name);}};
$("saveAudio").onclick=()=>{if(reference&&$("rights").checked)download(reference,referenceName);};
for(const k of ["name","transcript","script"])$(k).oninput=refresh;
$("saveProfile").onclick=()=>{if($("saveProfile").disabled)return;const lang=$("language").value;const data={schema_version:1,profile_name:$("name").value.trim(),reference_language:lang,model_candidate:lang==="ta"?"IndicF5":"Qwen3-TTS Base",reference_filename:referenceName,reference_transcript:$("transcript").value,script:$("script").value,rights_confirmed:true,voice_clone_verified:false};download(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}),"voice-profile.json");};
$("result").onchange=()=>{if(previewUrl)URL.revokeObjectURL(previewUrl);const f=$("result").files[0];previewUrl=f?URL.createObjectURL(f):null;if(previewUrl)$("preview").src=previewUrl;else {$("preview").removeAttribute("src");$("preview").load();}};
$("clear").onclick=clear;window.addEventListener("pagehide",()=>{epoch++;release();});refresh();