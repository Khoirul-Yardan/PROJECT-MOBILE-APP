import{b as bo,d as h,e as g,g as xa,h as Fe}from"./chunk-4WOPYPLX.js";var Ao=bo(Ve=>{"use strict";var Ru=g(),Au=Symbol.for("react.element"),Du=Symbol.for("react.fragment"),Bu=Object.prototype.hasOwnProperty,Fu=Ru.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED.ReactCurrentOwner,Tu={key:!0,ref:!0,__self:!0,__source:!0};function Ro(e,a,t){var o,r={},u=null,d=null;t!==void 0&&(u=""+t),a.key!==void 0&&(u=""+a.key),a.ref!==void 0&&(d=a.ref);for(o in a)Bu.call(a,o)&&!Tu.hasOwnProperty(o)&&(r[o]=a[o]);if(e&&e.defaultProps)for(o in a=e.defaultProps,a)r[o]===void 0&&(r[o]=a[o]);return{$$typeof:Au,type:e,key:u,ref:d,props:r,_owner:Fu.current}}Ve.Fragment=Du;Ve.jsx=Ro;Ve.jsxs=Ro});var oe=bo((Ys,Do)=>{"use strict";Do.exports=Ao()});var O=h(g());var k=h(g(),1);var Ks=!!(typeof window<"u"&&window.document&&window.document.createElement);function Z(e,a,{checkForDefaultPrevented:t=!0}={}){return function(r){if(e?.(r),t===!1||!r.defaultPrevented)return a?.(r)}}var Mo=h(g(),1);function Po(e,a){if(typeof e=="function")return e(a);e!=null&&(e.current=a)}function Mu(...e){return a=>{let t=!1,o=e.map(r=>{let u=Po(r,a);return!t&&typeof u=="function"&&(t=!0),u});if(t)return()=>{for(let r=0;r<o.length;r++){let u=o[r];typeof u=="function"?u():Po(e[r],null)}}}}function X(...e){return Mo.useCallback(Mu(...e),e)}var W=h(g(),1),ha=h(oe(),1);function Bo(e,a){let t=W.createContext(a),o=u=>{let{children:d,...l}=u,n=W.useMemo(()=>l,Object.values(l));return(0,ha.jsx)(t.Provider,{value:n,children:d})};o.displayName=e+"Provider";function r(u){let d=W.useContext(t);if(d)return d;if(a!==void 0)return a;throw new Error(`\`${u}\` must be used within \`${e}\``)}return[o,r]}function Fo(e,a=[]){let t=[];function o(u,d){let l=W.createContext(d),n=t.length;t=[...t,d];let f=i=>{let{scope:m,children:L,...I}=i,p=m?.[e]?.[n]||l,x=W.useMemo(()=>I,Object.values(I));return(0,ha.jsx)(p.Provider,{value:x,children:L})};f.displayName=u+"Provider";function c(i,m){let L=m?.[e]?.[n]||l,I=W.useContext(L);if(I)return I;if(d!==void 0)return d;throw new Error(`\`${i}\` must be used within \`${u}\``)}return[f,c]}let r=()=>{let u=t.map(d=>W.createContext(d));return function(l){let n=l?.[e]||u;return W.useMemo(()=>({[`__scope${e}`]:{...l,[e]:n}}),[l,n])}};return r.scopeName=e,[o,qu(r,...a)]}function qu(...e){let a=e[0];if(e.length===1)return a;let t=()=>{let o=e.map(r=>({useScope:r(),scopeName:r.scopeName}));return function(u){let d=o.reduce((l,{useScope:n,scopeName:f})=>{let i=n(u)[`__scope${f}`];return{...l,...i}},{});return W.useMemo(()=>({[`__scope${a.scopeName}`]:d}),[d])}};return t.scopeName=a.scopeName,t}var Ia=h(g(),1);var To=h(g(),1),Y=globalThis?.document?To.useLayoutEffect:()=>{};var Ou=Ia[" useId ".trim().toString()]||(()=>{}),Eu=0;function $e(e){let[a,t]=Ia.useState(Ou());return Y(()=>{e||t(o=>o??String(Eu++))},[e]),e||(a?`radix-${a}`:"")}var z=h(g(),1);var Xe=h(g(),1);var Uu=z[" useInsertionEffect ".trim().toString()]||Y;function qo({prop:e,defaultProp:a,onChange:t=()=>{},caller:o}){let[r,u,d]=Hu({defaultProp:a,onChange:t}),l=e!==void 0,n=l?e:r;{let c=z.useRef(e!==void 0);z.useEffect(()=>{let i=c.current;i!==l&&console.warn(`${o} is changing from ${i?"controlled":"uncontrolled"} to ${l?"controlled":"uncontrolled"}. Components should not switch from controlled to uncontrolled (or vice versa). Decide between using a controlled or uncontrolled value for the lifetime of the component.`),c.current=l},[l,o])}let f=z.useCallback(c=>{if(l){let i=Nu(c)?c(e):c;i!==e&&d.current?.(i)}else u(c)},[l,e,u,d]);return[n,f]}function Hu({defaultProp:e,onChange:a}){let[t,o]=z.useState(e),r=z.useRef(t),u=z.useRef(a);return Uu(()=>{u.current=a},[a]),z.useEffect(()=>{r.current!==t&&(u.current?.(t),r.current=t)},[t,r]),[t,o,u]}function Nu(e){return typeof e=="function"}var uf=Symbol("RADIX:SYNC_STATE");var B=h(g(),1);var Ho=h(g(),1),No=h(xa(),1);var T=h(g(),1);var _u=h(g(),1);function Oo(e,a){if(typeof e=="function")return e(a);e!=null&&(e.current=a)}function Eo(...e){return a=>{let t=!1,o=e.map(r=>{let u=Oo(r,a);return!t&&typeof u=="function"&&(t=!0),u});if(t)return()=>{for(let r=0;r<o.length;r++){let u=o[r];typeof u=="function"?u():Oo(e[r],null)}}}}var je=h(oe(),1);function Te(e){let a=Gu(e),t=T.forwardRef((o,r)=>{let{children:u,...d}=o,l=T.Children.toArray(u),n=l.find(zu);if(n){let f=n.props.children,c=l.map(i=>i===n?T.Children.count(f)>1?T.Children.only(null):T.isValidElement(f)?f.props.children:null:i);return(0,je.jsx)(a,{...d,ref:r,children:T.isValidElement(f)?T.cloneElement(f,void 0,c):null})}return(0,je.jsx)(a,{...d,ref:r,children:u})});return t.displayName=`${e}.Slot`,t}var Uo=Te("Slot");function Gu(e){let a=T.forwardRef((t,o)=>{let{children:r,...u}=t;if(T.isValidElement(r)){let d=$u(r),l=Vu(u,r.props);return r.type!==T.Fragment&&(l.ref=o?Eo(o,d):d),T.cloneElement(r,l)}return T.Children.count(r)>1?T.Children.only(null):null});return a.displayName=`${e}.SlotClone`,a}var Wu=Symbol("radix.slottable");function zu(e){return T.isValidElement(e)&&typeof e.type=="function"&&"__radixId"in e.type&&e.type.__radixId===Wu}function Vu(e,a){let t={...a};for(let o in a){let r=e[o],u=a[o];/^on[A-Z]/.test(o)?r&&u?t[o]=(...l)=>{let n=u(...l);return r(...l),n}:r&&(t[o]=r):o==="style"?t[o]={...r,...u}:o==="className"&&(t[o]=[r,u].filter(Boolean).join(" "))}return{...e,...t}}function $u(e){let a=Object.getOwnPropertyDescriptor(e.props,"ref")?.get,t=a&&"isReactWarning"in a&&a.isReactWarning;return t?e.ref:(a=Object.getOwnPropertyDescriptor(e,"ref")?.get,t=a&&"isReactWarning"in a&&a.isReactWarning,t?e.props.ref:e.props.ref||e.ref)}var _o=h(oe(),1),Xu=["a","button","div","form","h2","h3","img","input","label","li","nav","ol","p","select","span","svg","ul"],G=Xu.reduce((e,a)=>{let t=Te(`Primitive.${a}`),o=Ho.forwardRef((r,u)=>{let{asChild:d,...l}=r,n=d?t:a;return typeof window<"u"&&(window[Symbol.for("radix-ui")]=!0),(0,_o.jsx)(n,{...l,ref:u})});return o.displayName=`Primitive.${a}`,{...e,[a]:o}},{});function Go(e,a){e&&No.flushSync(()=>e.dispatchEvent(a))}var me=h(g(),1);function re(e){let a=me.useRef(e);return me.useEffect(()=>{a.current=e}),me.useMemo(()=>(...t)=>a.current?.(...t),[])}var Wo=h(g(),1);function zo(e,a=globalThis?.document){let t=re(e);Wo.useEffect(()=>{let o=r=>{r.key==="Escape"&&t(r)};return a.addEventListener("keydown",o,{capture:!0}),()=>a.removeEventListener("keydown",o,{capture:!0})},[t,a])}var Ca=h(oe(),1),ju="DismissableLayer",ga="dismissableLayer.update",Ku="dismissableLayer.pointerDownOutside",Zu="dismissableLayer.focusOutside",Vo,Xo=B.createContext({layers:new Set,layersWithOutsidePointerEventsDisabled:new Set,branches:new Set}),Sa=B.forwardRef((e,a)=>{let{disableOutsidePointerEvents:t=!1,onEscapeKeyDown:o,onPointerDownOutside:r,onFocusOutside:u,onInteractOutside:d,onDismiss:l,...n}=e,f=B.useContext(Xo),[c,i]=B.useState(null),m=c?.ownerDocument??globalThis?.document,[,L]=B.useState({}),I=X(a,S=>i(S)),p=Array.from(f.layers),[x]=[...f.layersWithOutsidePointerEventsDisabled].slice(-1),C=p.indexOf(x),v=c?p.indexOf(c):-1,M=f.layersWithOutsidePointerEventsDisabled.size>0,A=v>=C,D=Yu(S=>{let U=S.target,J=[...f.branches].some(se=>se.contains(U));!A||J||(r?.(S),d?.(S),S.defaultPrevented||l?.())},m),q=el(S=>{let U=S.target;[...f.branches].some(se=>se.contains(U))||(u?.(S),d?.(S),S.defaultPrevented||l?.())},m);return zo(S=>{v===f.layers.size-1&&(o?.(S),!S.defaultPrevented&&l&&(S.preventDefault(),l()))},m),B.useEffect(()=>{if(c)return t&&(f.layersWithOutsidePointerEventsDisabled.size===0&&(Vo=m.body.style.pointerEvents,m.body.style.pointerEvents="none"),f.layersWithOutsidePointerEventsDisabled.add(c)),f.layers.add(c),$o(),()=>{t&&f.layersWithOutsidePointerEventsDisabled.size===1&&(m.body.style.pointerEvents=Vo)}},[c,m,t,f]),B.useEffect(()=>()=>{c&&(f.layers.delete(c),f.layersWithOutsidePointerEventsDisabled.delete(c),$o())},[c,f]),B.useEffect(()=>{let S=()=>L({});return document.addEventListener(ga,S),()=>document.removeEventListener(ga,S)},[]),(0,Ca.jsx)(G.div,{...n,ref:I,style:{pointerEvents:M?A?"auto":"none":void 0,...e.style},onFocusCapture:Z(e.onFocusCapture,q.onFocusCapture),onBlurCapture:Z(e.onBlurCapture,q.onBlurCapture),onPointerDownCapture:Z(e.onPointerDownCapture,D.onPointerDownCapture)})});Sa.displayName=ju;var Qu="DismissableLayerBranch",Ju=B.forwardRef((e,a)=>{let t=B.useContext(Xo),o=B.useRef(null),r=X(a,o);return B.useEffect(()=>{let u=o.current;if(u)return t.branches.add(u),()=>{t.branches.delete(u)}},[t.branches]),(0,Ca.jsx)(G.div,{...e,ref:r})});Ju.displayName=Qu;function Yu(e,a=globalThis?.document){let t=re(e),o=B.useRef(!1),r=B.useRef(()=>{});return B.useEffect(()=>{let u=l=>{if(l.target&&!o.current){let f=function(){jo(Ku,t,c,{discrete:!0})};var n=f;let c={originalEvent:l};l.pointerType==="touch"?(a.removeEventListener("click",r.current),r.current=f,a.addEventListener("click",r.current,{once:!0})):f()}else a.removeEventListener("click",r.current);o.current=!1},d=window.setTimeout(()=>{a.addEventListener("pointerdown",u)},0);return()=>{window.clearTimeout(d),a.removeEventListener("pointerdown",u),a.removeEventListener("click",r.current)}},[a,t]),{onPointerDownCapture:()=>o.current=!0}}function el(e,a=globalThis?.document){let t=re(e),o=B.useRef(!1);return B.useEffect(()=>{let r=u=>{u.target&&!o.current&&jo(Zu,t,{originalEvent:u},{discrete:!1})};return a.addEventListener("focusin",r),()=>a.removeEventListener("focusin",r)},[a,t]),{onFocusCapture:()=>o.current=!0,onBlurCapture:()=>o.current=!1}}function $o(){let e=new CustomEvent(ga);document.dispatchEvent(e)}function jo(e,a,t,{discrete:o}){let r=t.originalEvent.target,u=new CustomEvent(e,{bubbles:!1,cancelable:!0,detail:t});a&&r.addEventListener(e,a,{once:!0}),o?Go(r,u):r.dispatchEvent(u)}var V=h(g(),1);var Yo=h(oe(),1),ya="focusScope.autoFocusOnMount",va="focusScope.autoFocusOnUnmount",Ko={bubbles:!1,cancelable:!0},al="FocusScope",wa=V.forwardRef((e,a)=>{let{loop:t=!1,trapped:o=!1,onMountAutoFocus:r,onUnmountAutoFocus:u,...d}=e,[l,n]=V.useState(null),f=re(r),c=re(u),i=V.useRef(null),m=X(a,p=>n(p)),L=V.useRef({paused:!1,pause(){this.paused=!0},resume(){this.paused=!1}}).current;V.useEffect(()=>{if(o){let v=function(q){if(L.paused||!l)return;let S=q.target;l.contains(S)?i.current=S:ue(i.current,{select:!0})},M=function(q){if(L.paused||!l)return;let S=q.relatedTarget;S!==null&&(l.contains(S)||ue(i.current,{select:!0}))},A=function(q){if(document.activeElement===document.body)for(let U of q)U.removedNodes.length>0&&ue(l)};var p=v,x=M,C=A;document.addEventListener("focusin",v),document.addEventListener("focusout",M);let D=new MutationObserver(A);return l&&D.observe(l,{childList:!0,subtree:!0}),()=>{document.removeEventListener("focusin",v),document.removeEventListener("focusout",M),D.disconnect()}}},[o,l,L.paused]),V.useEffect(()=>{if(l){Qo.add(L);let p=document.activeElement;if(!l.contains(p)){let C=new CustomEvent(ya,Ko);l.addEventListener(ya,f),l.dispatchEvent(C),C.defaultPrevented||(tl(dl(er(l)),{select:!0}),document.activeElement===p&&ue(l))}return()=>{l.removeEventListener(ya,f),setTimeout(()=>{let C=new CustomEvent(va,Ko);l.addEventListener(va,c),l.dispatchEvent(C),C.defaultPrevented||ue(p??document.body,{select:!0}),l.removeEventListener(va,c),Qo.remove(L)},0)}}},[l,f,c,L]);let I=V.useCallback(p=>{if(!t&&!o||L.paused)return;let x=p.key==="Tab"&&!p.altKey&&!p.ctrlKey&&!p.metaKey,C=document.activeElement;if(x&&C){let v=p.currentTarget,[M,A]=ol(v);M&&A?!p.shiftKey&&C===A?(p.preventDefault(),t&&ue(M,{select:!0})):p.shiftKey&&C===M&&(p.preventDefault(),t&&ue(A,{select:!0})):C===v&&p.preventDefault()}},[t,o,L.paused]);return(0,Yo.jsx)(G.div,{tabIndex:-1,...d,ref:m,onKeyDown:I})});wa.displayName=al;function tl(e,{select:a=!1}={}){let t=document.activeElement;for(let o of e)if(ue(o,{select:a}),document.activeElement!==t)return}function ol(e){let a=er(e),t=Zo(a,e),o=Zo(a.reverse(),e);return[t,o]}function er(e){let a=[],t=document.createTreeWalker(e,NodeFilter.SHOW_ELEMENT,{acceptNode:o=>{let r=o.tagName==="INPUT"&&o.type==="hidden";return o.disabled||o.hidden||r?NodeFilter.FILTER_SKIP:o.tabIndex>=0?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_SKIP}});for(;t.nextNode();)a.push(t.currentNode);return a}function Zo(e,a){for(let t of e)if(!rl(t,{upTo:a}))return t}function rl(e,{upTo:a}){if(getComputedStyle(e).visibility==="hidden")return!0;for(;e;){if(a!==void 0&&e===a)return!1;if(getComputedStyle(e).display==="none")return!0;e=e.parentElement}return!1}function ul(e){return e instanceof HTMLInputElement&&"select"in e}function ue(e,{select:a=!1}={}){if(e&&e.focus){let t=document.activeElement;e.focus({preventScroll:!0}),e!==t&&ul(e)&&a&&e.select()}}var Qo=ll();function ll(){let e=[];return{add(a){let t=e[0];a!==t&&t?.pause(),e=Jo(e,a),e.unshift(a)},remove(a){e=Jo(e,a),e[0]?.resume()}}}function Jo(e,a){let t=[...e],o=t.indexOf(a);return o!==-1&&t.splice(o,1),t}function dl(e){return e.filter(a=>a.tagName!=="A")}var Ke=h(g(),1),ar=h(xa(),1);var tr=h(oe(),1),sl="Portal",ka=Ke.forwardRef((e,a)=>{let{container:t,...o}=e,[r,u]=Ke.useState(!1);Y(()=>u(!0),[]);let d=t||r&&globalThis?.document?.body;return d?ar.default.createPortal((0,tr.jsx)(G.div,{...o,ref:a}),d):null});ka.displayName=sl;var H=h(g(),1);var or=h(g(),1);function fl(e,a){return or.useReducer((t,o)=>a[t][o]??t,e)}var qe=e=>{let{present:a,children:t}=e,o=nl(a),r=typeof t=="function"?t({present:o.isPresent}):H.Children.only(t),u=X(o.ref,il(r));return typeof t=="function"||o.isPresent?H.cloneElement(r,{ref:u}):null};qe.displayName="Presence";function nl(e){let[a,t]=H.useState(),o=H.useRef(null),r=H.useRef(e),u=H.useRef("none"),d=e?"mounted":"unmounted",[l,n]=fl(d,{mounted:{UNMOUNT:"unmounted",ANIMATION_OUT:"unmountSuspended"},unmountSuspended:{MOUNT:"mounted",ANIMATION_END:"unmounted"},unmounted:{MOUNT:"mounted"}});return H.useEffect(()=>{let f=Ze(o.current);u.current=l==="mounted"?f:"none"},[l]),Y(()=>{let f=o.current,c=r.current;if(c!==e){let m=u.current,L=Ze(f);e?n("MOUNT"):L==="none"||f?.display==="none"?n("UNMOUNT"):n(c&&m!==L?"ANIMATION_OUT":"UNMOUNT"),r.current=e}},[e,n]),Y(()=>{if(a){let f,c=a.ownerDocument.defaultView??window,i=L=>{let p=Ze(o.current).includes(CSS.escape(L.animationName));if(L.target===a&&p&&(n("ANIMATION_END"),!r.current)){let x=a.style.animationFillMode;a.style.animationFillMode="forwards",f=c.setTimeout(()=>{a.style.animationFillMode==="forwards"&&(a.style.animationFillMode=x)})}},m=L=>{L.target===a&&(u.current=Ze(o.current))};return a.addEventListener("animationstart",m),a.addEventListener("animationcancel",i),a.addEventListener("animationend",i),()=>{c.clearTimeout(f),a.removeEventListener("animationstart",m),a.removeEventListener("animationcancel",i),a.removeEventListener("animationend",i)}}else n("ANIMATION_END")},[a,n]),{isPresent:["mounted","unmountSuspended"].includes(l),ref:H.useCallback(f=>{o.current=f?getComputedStyle(f):null,t(f)},[])}}function Ze(e){return e?.animationName||"none"}function il(e){let a=Object.getOwnPropertyDescriptor(e.props,"ref")?.get,t=a&&"isReactWarning"in a&&a.isReactWarning;return t?e.ref:(a=Object.getOwnPropertyDescriptor(e,"ref")?.get,t=a&&"isReactWarning"in a&&a.isReactWarning,t?e.props.ref:e.props.ref||e.ref)}var ur=h(g(),1),ba=0;function lr(){ur.useEffect(()=>{let e=document.querySelectorAll("[data-radix-focus-guard]");return document.body.insertAdjacentElement("afterbegin",e[0]??rr()),document.body.insertAdjacentElement("beforeend",e[1]??rr()),ba++,()=>{ba===1&&document.querySelectorAll("[data-radix-focus-guard]").forEach(a=>a.remove()),ba--}},[])}function rr(){let e=document.createElement("span");return e.setAttribute("data-radix-focus-guard",""),e.tabIndex=0,e.style.outline="none",e.style.opacity="0",e.style.position="fixed",e.style.pointerEvents="none",e}var N=function(){return N=Object.assign||function(a){for(var t,o=1,r=arguments.length;o<r;o++){t=arguments[o];for(var u in t)Object.prototype.hasOwnProperty.call(t,u)&&(a[u]=t[u])}return a},N.apply(this,arguments)};function Qe(e,a){var t={};for(var o in e)Object.prototype.hasOwnProperty.call(e,o)&&a.indexOf(o)<0&&(t[o]=e[o]);if(e!=null&&typeof Object.getOwnPropertySymbols=="function")for(var r=0,o=Object.getOwnPropertySymbols(e);r<o.length;r++)a.indexOf(o[r])<0&&Object.prototype.propertyIsEnumerable.call(e,o[r])&&(t[o[r]]=e[o[r]]);return t}function dr(e,a,t){if(t||arguments.length===2)for(var o=0,r=a.length,u;o<r;o++)(u||!(o in a))&&(u||(u=Array.prototype.slice.call(a,0,o)),u[o]=a[o]);return e.concat(u||Array.prototype.slice.call(a))}var ta=h(g());var E=h(g());var fe="right-scroll-bar-position",ne="width-before-scroll-bar",Pa="with-scroll-bars-hidden",Ma="--removed-body-scroll-bar-size";function Je(e,a){return typeof e=="function"?e(a):e&&(e.current=a),e}var sr=h(g());function fr(e,a){var t=(0,sr.useState)(function(){return{value:e,callback:a,facade:{get current(){return t.value},set current(o){var r=t.value;r!==o&&(t.value=o,t.callback(o,r))}}}})[0];return t.callback=a,t.facade}var Ye=h(g());var cl=typeof window<"u"?Ye.useLayoutEffect:Ye.useEffect,nr=new WeakMap;function Ra(e,a){var t=fr(a||null,function(o){return e.forEach(function(r){return Je(r,o)})});return cl(function(){var o=nr.get(t);if(o){var r=new Set(o),u=new Set(e),d=t.current;r.forEach(function(l){u.has(l)||Je(l,null)}),u.forEach(function(l){r.has(l)||Je(l,d)})}nr.set(t,e)},[e]),t}function pl(e){return e}function ml(e,a){a===void 0&&(a=pl);var t=[],o=!1,r={read:function(){if(o)throw new Error("Sidecar: could not `read` from an `assigned` medium. `read` could be used only with `useMedium`.");return t.length?t[t.length-1]:e},useMedium:function(u){var d=a(u,o);return t.push(d),function(){t=t.filter(function(l){return l!==d})}},assignSyncMedium:function(u){for(o=!0;t.length;){var d=t;t=[],d.forEach(u)}t={push:function(l){return u(l)},filter:function(){return t}}},assignMedium:function(u){o=!0;var d=[];if(t.length){var l=t;t=[],l.forEach(u),d=t}var n=function(){var c=d;d=[],c.forEach(u)},f=function(){return Promise.resolve().then(n)};f(),t={push:function(c){d.push(c),f()},filter:function(c){return d=d.filter(c),t}}}};return r}function Aa(e){e===void 0&&(e={});var a=ml(null);return a.options=N({async:!0,ssr:!1},e),a}var ir=h(g()),cr=function(e){var a=e.sideCar,t=Qe(e,["sideCar"]);if(!a)throw new Error("Sidecar: please provide `sideCar` property to import the right car");var o=a.read();if(!o)throw new Error("Sidecar medium not found");return ir.createElement(o,N({},t))};cr.isSideCarExport=!0;function Da(e,a){return e.useMedium(a),cr}var ea=Aa();var Ba=function(){},Oe=E.forwardRef(function(e,a){var t=E.useRef(null),o=E.useState({onScrollCapture:Ba,onWheelCapture:Ba,onTouchMoveCapture:Ba}),r=o[0],u=o[1],d=e.forwardProps,l=e.children,n=e.className,f=e.removeScrollBar,c=e.enabled,i=e.shards,m=e.sideCar,L=e.noRelative,I=e.noIsolation,p=e.inert,x=e.allowPinchZoom,C=e.as,v=C===void 0?"div":C,M=e.gapMode,A=Qe(e,["forwardProps","children","className","removeScrollBar","enabled","shards","sideCar","noRelative","noIsolation","inert","allowPinchZoom","as","gapMode"]),D=m,q=Ra([t,a]),S=N(N({},A),r);return E.createElement(E.Fragment,null,c&&E.createElement(D,{sideCar:ea,removeScrollBar:f,shards:i,noRelative:L,noIsolation:I,inert:p,setCallbacks:u,allowPinchZoom:!!x,lockRef:t,gapMode:M}),d?E.cloneElement(E.Children.only(l),N(N({},S),{ref:q})):E.createElement(v,N({},S,{className:n,ref:q}),l))});Oe.defaultProps={enabled:!0,removeScrollBar:!0,inert:!1};Oe.classNames={fullWidth:ne,zeroRight:fe};var P=h(g());var xe=h(g());var Lr=h(g());var pr;var mr=function(){if(pr)return pr;if(typeof __webpack_nonce__<"u")return __webpack_nonce__};function Ll(){if(!document)return null;var e=document.createElement("style");e.type="text/css";var a=mr();return a&&e.setAttribute("nonce",a),e}function xl(e,a){e.styleSheet?e.styleSheet.cssText=a:e.appendChild(document.createTextNode(a))}function hl(e){var a=document.head||document.getElementsByTagName("head")[0];a.appendChild(e)}var Fa=function(){var e=0,a=null;return{add:function(t){e==0&&(a=Ll())&&(xl(a,t),hl(a)),e++},remove:function(){e--,!e&&a&&(a.parentNode&&a.parentNode.removeChild(a),a=null)}}};var Ta=function(){var e=Fa();return function(a,t){Lr.useEffect(function(){return e.add(a),function(){e.remove()}},[a&&t])}};var Ee=function(){var e=Ta(),a=function(t){var o=t.styles,r=t.dynamic;return e(o,r),null};return a};var Il={left:0,top:0,right:0,gap:0},qa=function(e){return parseInt(e||"",10)||0},gl=function(e){var a=window.getComputedStyle(document.body),t=a[e==="padding"?"paddingLeft":"marginLeft"],o=a[e==="padding"?"paddingTop":"marginTop"],r=a[e==="padding"?"paddingRight":"marginRight"];return[qa(t),qa(o),qa(r)]},Oa=function(e){if(e===void 0&&(e="margin"),typeof window>"u")return Il;var a=gl(e),t=document.documentElement.clientWidth,o=window.innerWidth;return{left:a[0],top:a[1],right:a[2],gap:Math.max(0,o-t+a[2]-a[0])}};var Cl=Ee(),Le="data-scroll-locked",Sl=function(e,a,t,o){var r=e.left,u=e.top,d=e.right,l=e.gap;return t===void 0&&(t="margin"),`
  .`.concat(Pa,` {
   overflow: hidden `).concat(o,`;
   padding-right: `).concat(l,"px ").concat(o,`;
  }
  body[`).concat(Le,`] {
    overflow: hidden `).concat(o,`;
    overscroll-behavior: contain;
    `).concat([a&&"position: relative ".concat(o,";"),t==="margin"&&`
    padding-left: `.concat(r,`px;
    padding-top: `).concat(u,`px;
    padding-right: `).concat(d,`px;
    margin-left:0;
    margin-top:0;
    margin-right: `).concat(l,"px ").concat(o,`;
    `),t==="padding"&&"padding-right: ".concat(l,"px ").concat(o,";")].filter(Boolean).join(""),`
  }
  
  .`).concat(fe,` {
    right: `).concat(l,"px ").concat(o,`;
  }
  
  .`).concat(ne,` {
    margin-right: `).concat(l,"px ").concat(o,`;
  }
  
  .`).concat(fe," .").concat(fe,` {
    right: 0 `).concat(o,`;
  }
  
  .`).concat(ne," .").concat(ne,` {
    margin-right: 0 `).concat(o,`;
  }
  
  body[`).concat(Le,`] {
    `).concat(Ma,": ").concat(l,`px;
  }
`)},xr=function(){var e=parseInt(document.body.getAttribute(Le)||"0",10);return isFinite(e)?e:0},yl=function(){xe.useEffect(function(){return document.body.setAttribute(Le,(xr()+1).toString()),function(){var e=xr()-1;e<=0?document.body.removeAttribute(Le):document.body.setAttribute(Le,e.toString())}},[])},Ea=function(e){var a=e.noRelative,t=e.noImportant,o=e.gapMode,r=o===void 0?"margin":o;yl();var u=xe.useMemo(function(){return Oa(r)},[r]);return xe.createElement(Cl,{styles:Sl(u,!a,r,t?"":"!important")})};var Ua=!1;if(typeof window<"u")try{Ue=Object.defineProperty({},"passive",{get:function(){return Ua=!0,!0}}),window.addEventListener("test",Ue,Ue),window.removeEventListener("test",Ue,Ue)}catch{Ua=!1}var Ue,ie=Ua?{passive:!1}:!1;var vl=function(e){return e.tagName==="TEXTAREA"},hr=function(e,a){if(!(e instanceof Element))return!1;var t=window.getComputedStyle(e);return t[a]!=="hidden"&&!(t.overflowY===t.overflowX&&!vl(e)&&t[a]==="visible")},wl=function(e){return hr(e,"overflowY")},kl=function(e){return hr(e,"overflowX")},Ha=function(e,a){var t=a.ownerDocument,o=a;do{typeof ShadowRoot<"u"&&o instanceof ShadowRoot&&(o=o.host);var r=Ir(e,o);if(r){var u=gr(e,o),d=u[1],l=u[2];if(d>l)return!0}o=o.parentNode}while(o&&o!==t.body);return!1},bl=function(e){var a=e.scrollTop,t=e.scrollHeight,o=e.clientHeight;return[a,t,o]},Pl=function(e){var a=e.scrollLeft,t=e.scrollWidth,o=e.clientWidth;return[a,t,o]},Ir=function(e,a){return e==="v"?wl(a):kl(a)},gr=function(e,a){return e==="v"?bl(a):Pl(a)},Ml=function(e,a){return e==="h"&&a==="rtl"?-1:1},Cr=function(e,a,t,o,r){var u=Ml(e,window.getComputedStyle(a).direction),d=u*o,l=t.target,n=a.contains(l),f=!1,c=d>0,i=0,m=0;do{if(!l)break;var L=gr(e,l),I=L[0],p=L[1],x=L[2],C=p-x-u*I;(I||C)&&Ir(e,l)&&(i+=C,m+=I);var v=l.parentNode;l=v&&v.nodeType===Node.DOCUMENT_FRAGMENT_NODE?v.host:v}while(!n&&l!==document.body||n&&(a.contains(l)||a===l));return(c&&(r&&Math.abs(i)<1||!r&&d>i)||!c&&(r&&Math.abs(m)<1||!r&&-d>m))&&(f=!0),f};var aa=function(e){return"changedTouches"in e?[e.changedTouches[0].clientX,e.changedTouches[0].clientY]:[0,0]},Sr=function(e){return[e.deltaX,e.deltaY]},yr=function(e){return e&&"current"in e?e.current:e},Rl=function(e,a){return e[0]===a[0]&&e[1]===a[1]},Al=function(e){return`
  .block-interactivity-`.concat(e,` {pointer-events: none;}
  .allow-interactivity-`).concat(e,` {pointer-events: all;}
`)},Dl=0,he=[];function vr(e){var a=P.useRef([]),t=P.useRef([0,0]),o=P.useRef(),r=P.useState(Dl++)[0],u=P.useState(Ee)[0],d=P.useRef(e);P.useEffect(function(){d.current=e},[e]),P.useEffect(function(){if(e.inert){document.body.classList.add("block-interactivity-".concat(r));var p=dr([e.lockRef.current],(e.shards||[]).map(yr),!0).filter(Boolean);return p.forEach(function(x){return x.classList.add("allow-interactivity-".concat(r))}),function(){document.body.classList.remove("block-interactivity-".concat(r)),p.forEach(function(x){return x.classList.remove("allow-interactivity-".concat(r))})}}},[e.inert,e.lockRef.current,e.shards]);var l=P.useCallback(function(p,x){if("touches"in p&&p.touches.length===2||p.type==="wheel"&&p.ctrlKey)return!d.current.allowPinchZoom;var C=aa(p),v=t.current,M="deltaX"in p?p.deltaX:v[0]-C[0],A="deltaY"in p?p.deltaY:v[1]-C[1],D,q=p.target,S=Math.abs(M)>Math.abs(A)?"h":"v";if("touches"in p&&S==="h"&&q.type==="range")return!1;var U=Ha(S,q);if(!U)return!0;if(U?D=S:(D=S==="v"?"h":"v",U=Ha(S,q)),!U)return!1;if(!o.current&&"changedTouches"in p&&(M||A)&&(o.current=D),!D)return!0;var J=o.current||D;return Cr(J,x,p,J==="h"?M:A,!0)},[]),n=P.useCallback(function(p){var x=p;if(!(!he.length||he[he.length-1]!==u)){var C="deltaY"in x?Sr(x):aa(x),v=a.current.filter(function(D){return D.name===x.type&&(D.target===x.target||x.target===D.shadowParent)&&Rl(D.delta,C)})[0];if(v&&v.should){x.cancelable&&x.preventDefault();return}if(!v){var M=(d.current.shards||[]).map(yr).filter(Boolean).filter(function(D){return D.contains(x.target)}),A=M.length>0?l(x,M[0]):!d.current.noIsolation;A&&x.cancelable&&x.preventDefault()}}},[]),f=P.useCallback(function(p,x,C,v){var M={name:p,delta:x,target:C,should:v,shadowParent:Bl(C)};a.current.push(M),setTimeout(function(){a.current=a.current.filter(function(A){return A!==M})},1)},[]),c=P.useCallback(function(p){t.current=aa(p),o.current=void 0},[]),i=P.useCallback(function(p){f(p.type,Sr(p),p.target,l(p,e.lockRef.current))},[]),m=P.useCallback(function(p){f(p.type,aa(p),p.target,l(p,e.lockRef.current))},[]);P.useEffect(function(){return he.push(u),e.setCallbacks({onScrollCapture:i,onWheelCapture:i,onTouchMoveCapture:m}),document.addEventListener("wheel",n,ie),document.addEventListener("touchmove",n,ie),document.addEventListener("touchstart",c,ie),function(){he=he.filter(function(p){return p!==u}),document.removeEventListener("wheel",n,ie),document.removeEventListener("touchmove",n,ie),document.removeEventListener("touchstart",c,ie)}},[]);var L=e.removeScrollBar,I=e.inert;return P.createElement(P.Fragment,null,I?P.createElement(u,{styles:Al(r)}):null,L?P.createElement(Ea,{noRelative:e.noRelative,gapMode:e.gapMode}):null)}function Bl(e){for(var a=null;e!==null;)e instanceof ShadowRoot&&(a=e.host,e=e.host),e=e.parentNode;return a}var wr=Da(ea,vr);var kr=ta.forwardRef(function(e,a){return ta.createElement(Oe,N({},e,{ref:a,sideCar:wr}))});kr.classNames=Oe.classNames;var Na=kr;var Fl=function(e){if(typeof document>"u")return null;var a=Array.isArray(e)?e[0]:e;return a.ownerDocument.body},Ie=new WeakMap,oa=new WeakMap,ra={},_a=0,br=function(e){return e&&(e.host||br(e.parentNode))},Tl=function(e,a){return a.map(function(t){if(e.contains(t))return t;var o=br(t);return o&&e.contains(o)?o:(console.error("aria-hidden",t,"in not contained inside",e,". Doing nothing"),null)}).filter(function(t){return!!t})},ql=function(e,a,t,o){var r=Tl(a,Array.isArray(e)?e:[e]);ra[t]||(ra[t]=new WeakMap);var u=ra[t],d=[],l=new Set,n=new Set(r),f=function(i){!i||l.has(i)||(l.add(i),f(i.parentNode))};r.forEach(f);var c=function(i){!i||n.has(i)||Array.prototype.forEach.call(i.children,function(m){if(l.has(m))c(m);else try{var L=m.getAttribute(o),I=L!==null&&L!=="false",p=(Ie.get(m)||0)+1,x=(u.get(m)||0)+1;Ie.set(m,p),u.set(m,x),d.push(m),p===1&&I&&oa.set(m,!0),x===1&&m.setAttribute(t,"true"),I||m.setAttribute(o,"true")}catch(C){console.error("aria-hidden: cannot operate on ",m,C)}})};return c(a),l.clear(),_a++,function(){d.forEach(function(i){var m=Ie.get(i)-1,L=u.get(i)-1;Ie.set(i,m),u.set(i,L),m||(oa.has(i)||i.removeAttribute(o),oa.delete(i)),L||i.removeAttribute(t)}),_a--,_a||(Ie=new WeakMap,Ie=new WeakMap,oa=new WeakMap,ra={})}},Pr=function(e,a,t){t===void 0&&(t="data-aria-hidden");var o=Array.from(Array.isArray(e)?e:[e]),r=a||Fl(e);return r?(o.push.apply(o,Array.from(r.querySelectorAll("[aria-live], script"))),ql(o,r,t,"aria-hidden")):function(){return null}};var w=h(oe(),1),la="Dialog",[Mr,oi]=Fo(la),[Ol,j]=Mr(la),Rr=e=>{let{__scopeDialog:a,children:t,open:o,defaultOpen:r,onOpenChange:u,modal:d=!0}=e,l=k.useRef(null),n=k.useRef(null),[f,c]=qo({prop:o,defaultProp:r??!1,onChange:u,caller:la});return(0,w.jsx)(Ol,{scope:a,triggerRef:l,contentRef:n,contentId:$e(),titleId:$e(),descriptionId:$e(),open:f,onOpenChange:c,onOpenToggle:k.useCallback(()=>c(i=>!i),[c]),modal:d,children:t})};Rr.displayName=la;var Ar="DialogTrigger",Dr=k.forwardRef((e,a)=>{let{__scopeDialog:t,...o}=e,r=j(Ar,t),u=X(a,r.triggerRef);return(0,w.jsx)(G.button,{type:"button","aria-haspopup":"dialog","aria-expanded":r.open,"aria-controls":r.contentId,"data-state":za(r.open),...o,ref:u,onClick:Z(e.onClick,r.onOpenToggle)})});Dr.displayName=Ar;var Ga="DialogPortal",[El,Br]=Mr(Ga,{forceMount:void 0}),Fr=e=>{let{__scopeDialog:a,forceMount:t,children:o,container:r}=e,u=j(Ga,a);return(0,w.jsx)(El,{scope:a,forceMount:t,children:k.Children.map(o,d=>(0,w.jsx)(qe,{present:t||u.open,children:(0,w.jsx)(ka,{asChild:!0,container:r,children:d})}))})};Fr.displayName=Ga;var ua="DialogOverlay",Tr=k.forwardRef((e,a)=>{let t=Br(ua,e.__scopeDialog),{forceMount:o=t.forceMount,...r}=e,u=j(ua,e.__scopeDialog);return u.modal?(0,w.jsx)(qe,{present:o||u.open,children:(0,w.jsx)(Hl,{...r,ref:a})}):null});Tr.displayName=ua;var Ul=Te("DialogOverlay.RemoveScroll"),Hl=k.forwardRef((e,a)=>{let{__scopeDialog:t,...o}=e,r=j(ua,t);return(0,w.jsx)(Na,{as:Ul,allowPinchZoom:!0,shards:[r.contentRef],children:(0,w.jsx)(G.div,{"data-state":za(r.open),...o,ref:a,style:{pointerEvents:"auto",...o.style}})})}),ce="DialogContent",qr=k.forwardRef((e,a)=>{let t=Br(ce,e.__scopeDialog),{forceMount:o=t.forceMount,...r}=e,u=j(ce,e.__scopeDialog);return(0,w.jsx)(qe,{present:o||u.open,children:u.modal?(0,w.jsx)(Nl,{...r,ref:a}):(0,w.jsx)(_l,{...r,ref:a})})});qr.displayName=ce;var Nl=k.forwardRef((e,a)=>{let t=j(ce,e.__scopeDialog),o=k.useRef(null),r=X(a,t.contentRef,o);return k.useEffect(()=>{let u=o.current;if(u)return Pr(u)},[]),(0,w.jsx)(Or,{...e,ref:r,trapFocus:t.open,disableOutsidePointerEvents:!0,onCloseAutoFocus:Z(e.onCloseAutoFocus,u=>{u.preventDefault(),t.triggerRef.current?.focus()}),onPointerDownOutside:Z(e.onPointerDownOutside,u=>{let d=u.detail.originalEvent,l=d.button===0&&d.ctrlKey===!0;(d.button===2||l)&&u.preventDefault()}),onFocusOutside:Z(e.onFocusOutside,u=>u.preventDefault())})}),_l=k.forwardRef((e,a)=>{let t=j(ce,e.__scopeDialog),o=k.useRef(!1),r=k.useRef(!1);return(0,w.jsx)(Or,{...e,ref:a,trapFocus:!1,disableOutsidePointerEvents:!1,onCloseAutoFocus:u=>{e.onCloseAutoFocus?.(u),u.defaultPrevented||(o.current||t.triggerRef.current?.focus(),u.preventDefault()),o.current=!1,r.current=!1},onInteractOutside:u=>{e.onInteractOutside?.(u),u.defaultPrevented||(o.current=!0,u.detail.originalEvent.type==="pointerdown"&&(r.current=!0));let d=u.target;t.triggerRef.current?.contains(d)&&u.preventDefault(),u.detail.originalEvent.type==="focusin"&&r.current&&u.preventDefault()}})}),Or=k.forwardRef((e,a)=>{let{__scopeDialog:t,trapFocus:o,onOpenAutoFocus:r,onCloseAutoFocus:u,...d}=e,l=j(ce,t),n=k.useRef(null),f=X(a,n);return lr(),(0,w.jsxs)(w.Fragment,{children:[(0,w.jsx)(wa,{asChild:!0,loop:!0,trapped:o,onMountAutoFocus:r,onUnmountAutoFocus:u,children:(0,w.jsx)(Sa,{role:"dialog",id:l.contentId,"aria-describedby":l.descriptionId,"aria-labelledby":l.titleId,"data-state":za(l.open),...d,ref:f,onDismiss:()=>l.onOpenChange(!1)})}),(0,w.jsxs)(w.Fragment,{children:[(0,w.jsx)(Gl,{titleId:l.titleId}),(0,w.jsx)(zl,{contentRef:n,descriptionId:l.descriptionId})]})]})}),Wa="DialogTitle",Er=k.forwardRef((e,a)=>{let{__scopeDialog:t,...o}=e,r=j(Wa,t);return(0,w.jsx)(G.h2,{id:r.titleId,...o,ref:a})});Er.displayName=Wa;var Ur="DialogDescription",Hr=k.forwardRef((e,a)=>{let{__scopeDialog:t,...o}=e,r=j(Ur,t);return(0,w.jsx)(G.p,{id:r.descriptionId,...o,ref:a})});Hr.displayName=Ur;var Nr="DialogClose",_r=k.forwardRef((e,a)=>{let{__scopeDialog:t,...o}=e,r=j(Nr,t);return(0,w.jsx)(G.button,{type:"button",...o,ref:a,onClick:Z(e.onClick,()=>r.onOpenChange(!1))})});_r.displayName=Nr;function za(e){return e?"open":"closed"}var Gr="DialogTitleWarning",[ri,Wr]=Bo(Gr,{contentName:ce,titleName:Wa,docsSlug:"dialog"}),Gl=({titleId:e})=>{let a=Wr(Gr),t=`\`${a.contentName}\` requires a \`${a.titleName}\` for the component to be accessible for screen reader users.

If you want to hide the \`${a.titleName}\`, you can wrap it with our VisuallyHidden component.

For more information, see https://radix-ui.com/primitives/docs/components/${a.docsSlug}`;return k.useEffect(()=>{e&&(document.getElementById(e)||console.error(t))},[t,e]),null},Wl="DialogDescriptionWarning",zl=({contentRef:e,descriptionId:a})=>{let o=`Warning: Missing \`Description\` or \`aria-describedby={undefined}\` for {${Wr(Wl).contentName}}.`;return k.useEffect(()=>{let r=e.current?.getAttribute("aria-describedby");a&&r&&(document.getElementById(a)||console.warn(o))},[o,e,a]),null},zr=Rr,Vr=Dr,Va=Fr,$a=Tr,Xa=qr,ja=Er,Ka=Hr,$r=_r;var sa=h(g());var Xr=e=>e.replace(/([a-z0-9])([A-Z])/g,"$1-$2").toLowerCase(),$l=e=>e.replace(/^([A-Z])|[\s-_]+(\w)/g,(a,t,o)=>o?o.toUpperCase():t.toLowerCase()),Za=e=>{let a=$l(e);return a.charAt(0).toUpperCase()+a.slice(1)},da=(...e)=>e.filter((a,t,o)=>!!a&&a.trim()!==""&&o.indexOf(a)===t).join(" ").trim(),jr=e=>{for(let a in e)if(a.startsWith("aria-")||a==="role"||a==="title")return!0};var He=h(g());var Kr={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:2,strokeLinecap:"round",strokeLinejoin:"round"};var Zr=(0,He.forwardRef)(({color:e="currentColor",size:a=24,strokeWidth:t=2,absoluteStrokeWidth:o,className:r="",children:u,iconNode:d,...l},n)=>(0,He.createElement)("svg",{ref:n,...Kr,width:a,height:a,stroke:e,strokeWidth:o?Number(t)*24/Number(a):t,className:da("lucide",r),...!u&&!jr(l)&&{"aria-hidden":"true"},...l},[...d.map(([f,c])=>(0,He.createElement)(f,c)),...Array.isArray(u)?u:[u]]));var s=(e,a)=>{let t=(0,sa.forwardRef)(({className:o,...r},u)=>(0,sa.createElement)(Zr,{ref:u,iconNode:a,className:da(`lucide-${Xr(Za(e))}`,`lucide-${e}`,o),...r}));return t.displayName=Za(e),t};var Xl=[["path",{d:"M19 3H5",key:"1236rx"}],["path",{d:"M12 21V7",key:"gj6g52"}],["path",{d:"m6 15 6 6 6-6",key:"h15q88"}]],Qa=s("arrow-down-from-line",Xl);var jl=[["path",{d:"m9 6-6 6 6 6",key:"7v63n9"}],["path",{d:"M3 12h14",key:"13k4hi"}],["path",{d:"M21 19V5",key:"b4bplr"}]],Ja=s("arrow-left-from-line",jl);var Kl=[["path",{d:"M3 5v14",key:"1nt18q"}],["path",{d:"M21 12H7",key:"13ipq5"}],["path",{d:"m15 18 6-6-6-6",key:"6tx3qv"}]],Ya=s("arrow-right-from-line",Kl);var Zl=[["path",{d:"m18 9-6-6-6 6",key:"kcunyi"}],["path",{d:"M12 3v14",key:"7cf3v8"}],["path",{d:"M5 21h14",key:"11awu3"}]],et=s("arrow-up-from-line",Zl);var Ql=[["circle",{cx:"9",cy:"9",r:"7",key:"p2h5vp"}],["circle",{cx:"15",cy:"15",r:"7",key:"19ennj"}]],at=s("blend",Ql);var Jl=[["path",{d:"M10 22V7a1 1 0 0 0-1-1H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5a1 1 0 0 0-1-1H2",key:"1ah6g2"}],["rect",{x:"14",y:"2",width:"8",height:"8",rx:"1",key:"88lufb"}]],tt=s("blocks",Jl);var Yl=[["path",{d:"M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z",key:"hh9hay"}],["path",{d:"m3.3 7 8.7 5 8.7-5",key:"g66t2b"}],["path",{d:"M12 22V12",key:"d0xqtd"}]],ot=s("box",Yl);var ed=[["path",{d:"M12 20v-9",key:"1qisl0"}],["path",{d:"M14 7a4 4 0 0 1 4 4v3a6 6 0 0 1-12 0v-3a4 4 0 0 1 4-4z",key:"uouzyp"}],["path",{d:"M14.12 3.88 16 2",key:"qol33r"}],["path",{d:"M21 21a4 4 0 0 0-3.81-4",key:"1b0z45"}],["path",{d:"M21 5a4 4 0 0 1-3.55 3.97",key:"5cxbf6"}],["path",{d:"M22 13h-4",key:"1jl80f"}],["path",{d:"M3 21a4 4 0 0 1 3.81-4",key:"1fjd4g"}],["path",{d:"M3 5a4 4 0 0 0 3.55 3.97",key:"1d7oge"}],["path",{d:"M6 13H2",key:"82j7cp"}],["path",{d:"m8 2 1.88 1.88",key:"fmnt4t"}],["path",{d:"M9 7.13V6a3 3 0 1 1 6 0v1.13",key:"1vgav8"}]],rt=s("bug",ed);var ad=[["path",{d:"M13.997 4a2 2 0 0 1 1.76 1.05l.486.9A2 2 0 0 0 18.003 7H20a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h1.997a2 2 0 0 0 1.759-1.048l.489-.904A2 2 0 0 1 10.004 4z",key:"18u6gg"}],["circle",{cx:"12",cy:"13",r:"3",key:"1vg3eu"}]],ut=s("camera",ad);var td=[["path",{d:"M20 6 9 17l-5-5",key:"1gmf2c"}]],lt=s("check",td);var od=[["path",{d:"m6 9 6 6 6-6",key:"qrunsl"}]],dt=s("chevron-down",od);var rd=[["path",{d:"m15 18-6-6 6-6",key:"1wnfg3"}]],st=s("chevron-left",rd);var ud=[["path",{d:"m9 18 6-6-6-6",key:"mthhwq"}]],ft=s("chevron-right",ud);var ld=[["path",{d:"M10.88 21.94 15.46 14",key:"xkve6t"}],["path",{d:"M21.17 8H12",key:"19dcdn"}],["path",{d:"M3.95 6.06 8.54 14",key:"g8jz9m"}],["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["circle",{cx:"12",cy:"12",r:"4",key:"4exip2"}]],ge=s("chromium",ld);var dd=[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"m16 12-4-4-4 4",key:"177agl"}],["path",{d:"M12 16V8",key:"1sbj14"}]],Ce=s("circle-arrow-up",dd);var sd=[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3",key:"1u773s"}],["path",{d:"M12 17h.01",key:"p32p05"}]],ee=s("circle-question-mark",sd);var fd=[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"m15 9-6 6",key:"1uzhvr"}],["path",{d:"m9 9 6 6",key:"z0biqf"}]],Se=s("circle-x",fd);var nd=[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}]],nt=s("circle",nd);var id=[["path",{d:"m2 2 20 20",key:"1ooewy"}],["path",{d:"M5.782 5.782A7 7 0 0 0 9 19h8.5a4.5 4.5 0 0 0 1.307-.193",key:"yfwify"}],["path",{d:"M21.532 16.5A4.5 4.5 0 0 0 17.5 10h-1.79A7.008 7.008 0 0 0 10 5.07",key:"jlfiyv"}]],it=s("cloud-off",id);var cd=[["line",{x1:"15",x2:"15",y1:"12",y2:"18",key:"1p7wdc"}],["line",{x1:"12",x2:"18",y1:"15",y2:"15",key:"1nscbv"}],["rect",{width:"14",height:"14",x:"8",y:"8",rx:"2",ry:"2",key:"17jyea"}],["path",{d:"M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2",key:"zix9uf"}]],ct=s("copy-plus",cd);var pd=[["rect",{width:"14",height:"14",x:"8",y:"8",rx:"2",ry:"2",key:"17jyea"}],["path",{d:"M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2",key:"zix9uf"}]],pt=s("copy",pd);var md=[["ellipse",{cx:"12",cy:"5",rx:"9",ry:"3",key:"msslwz"}],["path",{d:"M3 5V19A9 3 0 0 0 21 19V5",key:"1wlel7"}],["path",{d:"M3 12A9 3 0 0 0 21 12",key:"mv7ke4"}]],mt=s("database",md);var Ld=[["path",{d:"M12 15V3",key:"m9g1x1"}],["path",{d:"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4",key:"ih7n3h"}],["path",{d:"m7 10 5 5 5-5",key:"brsn70"}]],Lt=s("download",Ld);var xd=[["path",{d:"M21 21H8a2 2 0 0 1-1.42-.587l-3.994-3.999a2 2 0 0 1 0-2.828l10-10a2 2 0 0 1 2.829 0l5.999 6a2 2 0 0 1 0 2.828L12.834 21",key:"g5wo59"}],["path",{d:"m5.082 11.09 8.828 8.828",key:"1wx5vj"}]],xt=s("eraser",xd);var hd=[["path",{d:"M15 3h6v6",key:"1q9fwt"}],["path",{d:"M10 14 21 3",key:"gplh6r"}],["path",{d:"M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6",key:"a6xqqp"}]],ht=s("external-link",hd);var Id=[["path",{d:"M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49",key:"ct8e1f"}],["path",{d:"M14.084 14.158a3 3 0 0 1-4.242-4.242",key:"151rxh"}],["path",{d:"M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143",key:"13bj9a"}],["path",{d:"m2 2 20 20",key:"1ooewy"}]],It=s("eye-off",Id);var gd=[["path",{d:"M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0",key:"1nclc0"}],["circle",{cx:"12",cy:"12",r:"3",key:"1v7zrd"}]],gt=s("eye",gd);var Cd=[["path",{d:"M4 22h14a2 2 0 0 0 2-2V7l-5-5H6a2 2 0 0 0-2 2v4",key:"1pf5j1"}],["path",{d:"M14 2v4a2 2 0 0 0 2 2h4",key:"tnqrlb"}],["path",{d:"m5 12-3 3 3 3",key:"oke12k"}],["path",{d:"m9 18 3-3-3-3",key:"112psh"}]],Ct=s("file-code-2",Cd);var Sd=[["path",{d:"M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z",key:"1rqfz7"}],["path",{d:"M14 2v4a2 2 0 0 0 2 2h4",key:"tnqrlb"}],["path",{d:"M10 9H8",key:"b1mrlr"}],["path",{d:"M16 13H8",key:"t4e002"}],["path",{d:"M16 17H8",key:"z1uh3a"}]],St=s("file-text",Sd);var yd=[["circle",{cx:"12",cy:"12",r:"3",key:"1v7zrd"}],["path",{d:"M3 7V5a2 2 0 0 1 2-2h2",key:"aa7l1z"}],["path",{d:"M17 3h2a2 2 0 0 1 2 2v2",key:"4qcy5o"}],["path",{d:"M21 17v2a2 2 0 0 1-2 2h-2",key:"6vwrx8"}],["path",{d:"M7 21H5a2 2 0 0 1-2-2v-2",key:"ioqczr"}]],yt=s("focus",yd);var vd=[["path",{d:"M2 7v10",key:"a2pl2d"}],["path",{d:"M6 5v14",key:"1kq3d7"}],["rect",{width:"12",height:"18",x:"10",y:"3",rx:"2",key:"13i7bc"}]],vt=s("gallery-horizontal-end",vd);var wd=[["path",{d:"M7 2h10",key:"nczekb"}],["path",{d:"M5 6h14",key:"u2x4p"}],["rect",{width:"18",height:"12",x:"3",y:"10",rx:"2",key:"l0tzu3"}]],wt=s("gallery-vertical-end",wd);var kd=[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20",key:"13o1zl"}],["path",{d:"M2 12h20",key:"9i4pu4"}]],kt=s("globe",kd);var bd=[["rect",{width:"18",height:"18",x:"3",y:"3",rx:"2",key:"afitv7"}],["path",{d:"M3 9h18",key:"1pudct"}],["path",{d:"M3 15h18",key:"5xshup"}],["path",{d:"M9 3v18",key:"fh3hqa"}],["path",{d:"M15 3v18",key:"14nvp0"}]],ae=s("grid-3x3",bd);var Pd=[["circle",{cx:"12",cy:"5",r:"1",key:"gxeob9"}],["circle",{cx:"19",cy:"5",r:"1",key:"w8mnmm"}],["circle",{cx:"5",cy:"5",r:"1",key:"lttvr7"}],["circle",{cx:"12",cy:"12",r:"1",key:"41hilf"}],["circle",{cx:"19",cy:"12",r:"1",key:"1wjl8i"}],["circle",{cx:"5",cy:"12",r:"1",key:"1pcz8c"}],["circle",{cx:"12",cy:"19",r:"1",key:"lyex9k"}],["circle",{cx:"19",cy:"19",r:"1",key:"shf9b7"}],["circle",{cx:"5",cy:"19",r:"1",key:"bfqh0e"}]],bt=s("grip",Pd);var Md=[["path",{d:"M5 22h14",key:"ehvnwv"}],["path",{d:"M5 2h14",key:"pdyrp9"}],["path",{d:"M17 22v-4.172a2 2 0 0 0-.586-1.414L12 12l-4.414 4.414A2 2 0 0 0 7 17.828V22",key:"1d314k"}],["path",{d:"M7 2v4.172a2 2 0 0 0 .586 1.414L12 12l4.414-4.414A2 2 0 0 0 17 6.172V2",key:"1vvvr6"}]],Pt=s("hourglass",Md);var Rd=[["path",{d:"M12 3v12",key:"1x0j5s"}],["path",{d:"m8 11 4 4 4-4",key:"1dohi6"}],["path",{d:"M8 5H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-4",key:"1ywtjm"}]],Mt=s("import",Rd);var Ad=[["path",{d:"M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5",key:"1gvzjb"}],["path",{d:"M9 18h6",key:"x1upvd"}],["path",{d:"M10 22h4",key:"ceow96"}]],Rt=s("lightbulb",Ad);var Dd=[["path",{d:"M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71",key:"1cjeqo"}],["path",{d:"M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71",key:"19qd67"}]],At=s("link",Dd);var Bd=[["path",{d:"M12 2v4",key:"3427ic"}],["path",{d:"m16.2 7.8 2.9-2.9",key:"r700ao"}],["path",{d:"M18 12h4",key:"wj9ykh"}],["path",{d:"m16.2 16.2 2.9 2.9",key:"1bxg5t"}],["path",{d:"M12 18v4",key:"jadmvz"}],["path",{d:"m4.9 19.1 2.9-2.9",key:"bwix9q"}],["path",{d:"M2 12h4",key:"j09sii"}],["path",{d:"m4.9 4.9 2.9 2.9",key:"giyufr"}]],Dt=s("loader",Bd);var Fd=[["path",{d:"m10 17 5-5-5-5",key:"1bsop3"}],["path",{d:"M15 12H3",key:"6jk70r"}],["path",{d:"M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4",key:"u53s6r"}]],Bt=s("log-in",Fd);var Td=[["path",{d:"m16 17 5-5-5-5",key:"1bji2h"}],["path",{d:"M21 12H9",key:"dn1m92"}],["path",{d:"M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4",key:"1uf3rs"}]],Ft=s("log-out",Td);var qd=[["rect",{width:"18",height:"11",x:"3",y:"11",rx:"2",ry:"2",key:"1w4ew1"}],["path",{d:"M7 11V7a5 5 0 0 1 10 0v4",key:"fwvmzm"}]],Tt=s("lock",qd);var Od=[["path",{d:"M8 3H5a2 2 0 0 0-2 2v3",key:"1dcmit"}],["path",{d:"M21 8V5a2 2 0 0 0-2-2h-3",key:"1e4gt3"}],["path",{d:"M3 16v3a2 2 0 0 0 2 2h3",key:"wsl5sc"}],["path",{d:"M16 21h3a2 2 0 0 0 2-2v-3",key:"18trek"}]],qt=s("maximize",Od);var Ed=[["path",{d:"M4 5h16",key:"1tepv9"}],["path",{d:"M4 12h16",key:"1lakjw"}],["path",{d:"M4 19h16",key:"1djgab"}]],Ot=s("menu",Ed);var Ud=[["path",{d:"M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719",key:"1sd12s"}],["path",{d:"M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3",key:"1u773s"}],["path",{d:"M12 17h.01",key:"p32p05"}]],ye=s("message-circle-question-mark",Ud);var Hd=[["path",{d:"m14 10 7-7",key:"oa77jy"}],["path",{d:"M20 10h-6V4",key:"mjg0md"}],["path",{d:"m3 21 7-7",key:"tjx5ai"}],["path",{d:"M4 14h6v6",key:"rmj7iw"}]],Et=s("minimize-2",Hd);var Nd=[["path",{d:"M5 12h14",key:"1ays0h"}]],Ut=s("minus",Nd);var _d=[["path",{d:"M18 8V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h8",key:"10dyio"}],["path",{d:"M10 19v-3.96 3.15",key:"1irgej"}],["path",{d:"M7 19h5",key:"qswx4l"}],["rect",{width:"6",height:"10",x:"16",y:"12",rx:"2",key:"1egngj"}]],Ht=s("monitor-smartphone",_d);var Gd=[["path",{d:"m14.5 12.5-5-5",key:"1jahn5"}],["path",{d:"m9.5 12.5 5-5",key:"1k2t7b"}],["rect",{width:"20",height:"14",x:"2",y:"3",rx:"2",key:"48i651"}],["path",{d:"M12 17v4",key:"1riwvh"}],["path",{d:"M8 21h8",key:"1ev6f3"}]],Nt=s("monitor-x",Gd);var Wd=[["rect",{width:"20",height:"14",x:"2",y:"3",rx:"2",key:"48i651"}],["line",{x1:"8",x2:"16",y1:"21",y2:"21",key:"1svkeh"}],["line",{x1:"12",x2:"12",y1:"17",y2:"21",key:"vw1qmm"}]],_t=s("monitor",Wd);var zd=[["path",{d:"M4.037 4.688a.495.495 0 0 1 .651-.651l16 6.5a.5.5 0 0 1-.063.947l-6.124 1.58a2 2 0 0 0-1.438 1.435l-1.579 6.126a.5.5 0 0 1-.947.063z",key:"edeuup"}]],Gt=s("mouse-pointer-2",zd);var Vd=[["path",{d:"M13 5H19V11",key:"1n1gyv"}],["path",{d:"M19 5L5 19",key:"72u4yj"}]],Wt=s("move-up-right",Vd);var $d=[["path",{d:"M12 22a1 1 0 0 1 0-20 10 9 0 0 1 10 9 5 5 0 0 1-5 5h-2.25a1.75 1.75 0 0 0-1.4 2.8l.3.4a1.75 1.75 0 0 1-1.4 2.8z",key:"e79jfc"}],["circle",{cx:"13.5",cy:"6.5",r:".5",fill:"currentColor",key:"1okk4w"}],["circle",{cx:"17.5",cy:"10.5",r:".5",fill:"currentColor",key:"f64h9f"}],["circle",{cx:"6.5",cy:"12.5",r:".5",fill:"currentColor",key:"qy21gx"}],["circle",{cx:"8.5",cy:"7.5",r:".5",fill:"currentColor",key:"fotxhn"}]],zt=s("palette",$d);var Xd=[["path",{d:"M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z",key:"1a8usu"}]],ve=s("pen",Xd);var jd=[["path",{d:"M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z",key:"10ikf1"}]],Vt=s("play",jd);var Kd=[["path",{d:"M5 12h14",key:"1ays0h"}],["path",{d:"M12 5v14",key:"s699le"}]],$t=s("plus",Kd);var Zd=[["path",{d:"M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8",key:"v9h5vc"}],["path",{d:"M21 3v5h-5",key:"1q7to0"}],["path",{d:"M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16",key:"3uifl3"}],["path",{d:"M8 16H3v5",key:"1cv678"}]],Xt=s("refresh-cw",Zd);var Qd=[["path",{d:"M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8",key:"1357e3"}],["path",{d:"M3 3v5h5",key:"1xhq8a"}]],jt=s("rotate-ccw",Qd);var Jd=[["path",{d:"M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8",key:"1p45f6"}],["path",{d:"M21 3v5h-5",key:"1q7to0"}]],Kt=s("rotate-cw",Jd);var Yd=[["path",{d:"M12 15v-3.014",key:"aw6ppf"}],["path",{d:"M16 15v-3.014",key:"9e0vc7"}],["path",{d:"M20 6H4",key:"1lfz86"}],["path",{d:"M20 8V4",key:"1l2g47"}],["path",{d:"M4 8V4",key:"sppxzt"}],["path",{d:"M8 15v-3.014",key:"when08"}],["rect",{x:"3",y:"12",width:"18",height:"7",rx:"1",key:"1ucwdz"}]],Zt=s("ruler-dimension-line",Yd);var es=[["path",{d:"M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.41 2.41 0 0 1 0-3.4l2.6-2.6a2.41 2.41 0 0 1 3.4 0Z",key:"icamh8"}],["path",{d:"m14.5 12.5 2-2",key:"inckbg"}],["path",{d:"m11.5 9.5 2-2",key:"fmmyf7"}],["path",{d:"m8.5 6.5 2-2",key:"vc6u1g"}],["path",{d:"m17.5 15.5 2-2",key:"wo5hmg"}]],Qt=s("ruler",es);var as=[["path",{d:"m21 21-4.34-4.34",key:"14j7rj"}],["circle",{cx:"11",cy:"11",r:"8",key:"4ej97u"}]],Jt=s("search",as);var ts=[["path",{d:"M14 17H5",key:"gfn3mx"}],["path",{d:"M19 7h-9",key:"6i9tg"}],["circle",{cx:"17",cy:"17",r:"3",key:"18b49y"}],["circle",{cx:"7",cy:"7",r:"3",key:"dfmy0x"}]],Yt=s("settings-2",ts);var os=[["path",{d:"M9.671 4.136a2.34 2.34 0 0 1 4.659 0 2.34 2.34 0 0 0 3.319 1.915 2.34 2.34 0 0 1 2.33 4.033 2.34 2.34 0 0 0 0 3.831 2.34 2.34 0 0 1-2.33 4.033 2.34 2.34 0 0 0-3.319 1.915 2.34 2.34 0 0 1-4.659 0 2.34 2.34 0 0 0-3.32-1.915 2.34 2.34 0 0 1-2.33-4.033 2.34 2.34 0 0 0 0-3.831A2.34 2.34 0 0 1 6.35 6.051a2.34 2.34 0 0 0 3.319-1.915",key:"1i5ecw"}],["circle",{cx:"12",cy:"12",r:"3",key:"1v7zrd"}]],eo=s("settings",os);var rs=[["path",{d:"M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z",key:"oel41y"}]],ao=s("shield",rs);var us=[["path",{d:"M8 7v7",key:"1x2jlm"}],["path",{d:"M12 7v4",key:"xawao1"}],["path",{d:"M16 7v9",key:"1hp2iy"}],["path",{d:"M5 3a2 2 0 0 0-2 2",key:"y57alp"}],["path",{d:"M9 3h1",key:"1yesri"}],["path",{d:"M14 3h1",key:"1ec4yj"}],["path",{d:"M19 3a2 2 0 0 1 2 2",key:"18rm91"}],["path",{d:"M21 9v1",key:"mxsmne"}],["path",{d:"M21 14v1",key:"169vum"}],["path",{d:"M21 19a2 2 0 0 1-2 2",key:"1j7049"}],["path",{d:"M14 21h1",key:"v9vybs"}],["path",{d:"M9 21h1",key:"15o7lz"}],["path",{d:"M5 21a2 2 0 0 1-2-2",key:"sbafld"}],["path",{d:"M3 14v1",key:"vnatye"}],["path",{d:"M3 9v1",key:"1r0deq"}]],we=s("square-dashed-kanban",us);var ls=[["path",{d:"M12.034 12.681a.498.498 0 0 1 .647-.647l9 3.5a.5.5 0 0 1-.033.943l-3.444 1.068a1 1 0 0 0-.66.66l-1.067 3.443a.5.5 0 0 1-.943.033z",key:"xwnzip"}],["path",{d:"M5 3a2 2 0 0 0-2 2",key:"y57alp"}],["path",{d:"M19 3a2 2 0 0 1 2 2",key:"18rm91"}],["path",{d:"M5 21a2 2 0 0 1-2-2",key:"sbafld"}],["path",{d:"M9 3h1",key:"1yesri"}],["path",{d:"M9 21h2",key:"1qve2z"}],["path",{d:"M14 3h1",key:"1ec4yj"}],["path",{d:"M3 9v1",key:"1r0deq"}],["path",{d:"M21 9v2",key:"p14lih"}],["path",{d:"M3 14v1",key:"vnatye"}]],ke=s("square-dashed-mouse-pointer",ls);var ds=[["rect",{width:"18",height:"18",x:"3",y:"3",rx:"2",key:"afitv7"}]],to=s("square",ds);var ss=[["rect",{width:"10",height:"14",x:"3",y:"8",rx:"2",key:"1vrsiq"}],["path",{d:"M5 4a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2h-2.4",key:"1j4zmg"}],["path",{d:"M8 18h.01",key:"lrp35t"}]],oo=s("tablet-smartphone",ss);var fs=[["path",{d:"M10 11v6",key:"nco0om"}],["path",{d:"M14 11v6",key:"outv1u"}],["path",{d:"M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6",key:"miytrc"}],["path",{d:"M3 6h18",key:"d0wm0j"}],["path",{d:"M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2",key:"e791ji"}]],ro=s("trash-2",fs);var ns=[["path",{d:"M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6",key:"miytrc"}],["path",{d:"M3 6h18",key:"d0wm0j"}],["path",{d:"M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2",key:"e791ji"}]],uo=s("trash",ns);var is=[["path",{d:"m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3",key:"wmoenq"}],["path",{d:"M12 9v4",key:"juzpu7"}],["path",{d:"M12 17h.01",key:"p32p05"}]],be=s("triangle-alert",is);var cs=[["path",{d:"M22 4s-.7 2.1-2 3.4c1.6 10-9.4 17.3-18 11.6 2.2.1 4.4-.6 6-2C3 15.5.5 9.6 3 5c2.2 2.6 5.6 4.1 9 4-.9-4.2 4-6.6 7-3.8 1.1 0 3-1.2 3-1.2z",key:"pff0z6"}]],lo=s("twitter",cs);var ps=[["path",{d:"M12 4v16",key:"1654pz"}],["path",{d:"M4 7V5a1 1 0 0 1 1-1h14a1 1 0 0 1 1 1v2",key:"e0r10z"}],["path",{d:"M9 20h6",key:"s66wpe"}]],so=s("type",ps);var ms=[["path",{d:"M12 3v12",key:"1x0j5s"}],["path",{d:"m17 8-5-5-5 5",key:"7q97r8"}],["path",{d:"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4",key:"ih7n3h"}]],fo=s("upload",ms);var Ls=[["path",{d:"M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2",key:"975kel"}],["circle",{cx:"12",cy:"7",r:"4",key:"17ys0d"}]],no=s("user",Ls);var xs=[["path",{d:"M18 6 6 18",key:"1bl5f8"}],["path",{d:"m6 6 12 12",key:"d8bk6v"}]],Ne=s("x",xs);var hs=[["path",{d:"M2.5 17a24.12 24.12 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.56 49.56 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24.12 24.12 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.55 49.55 0 0 1-16.2 0A2 2 0 0 1 2.5 17",key:"1q2vi4"}],["path",{d:"m10 15 5-3-5-3z",key:"1jp15x"}]],io=s("youtube",hs);var Is=[["circle",{cx:"11",cy:"11",r:"8",key:"4ej97u"}],["line",{x1:"21",x2:"16.65",y1:"21",y2:"16.65",key:"13gj7c"}],["line",{x1:"11",x2:"11",y1:"8",y2:"14",key:"1vmskp"}],["line",{x1:"8",x2:"14",y1:"11",y2:"11",key:"durymu"}]],co=s("zoom-in",Is);var gs=[["circle",{cx:"11",cy:"11",r:"8",key:"4ej97u"}],["line",{x1:"21",x2:"16.65",y1:"21",y2:"16.65",key:"13gj7c"}],["line",{x1:"8",x2:"14",y1:"11",y2:"11",key:"durymu"}]],po=s("zoom-out",gs);function Qr(e){var a,t,o="";if(typeof e=="string"||typeof e=="number")o+=e;else if(typeof e=="object")if(Array.isArray(e))for(a=0;a<e.length;a++)e[a]&&(t=Qr(e[a]))&&(o&&(o+=" "),o+=t);else for(a in e)e[a]&&(o&&(o+=" "),o+=a);return o}function fa(){for(var e,a,t=0,o="";t<arguments.length;)(e=arguments[t++])&&(a=Qr(e))&&(o&&(o+=" "),o+=a);return o}var Jr=e=>typeof e=="boolean"?"".concat(e):e===0?"0":e,Yr=fa,na=(e,a)=>t=>{var o;if(a?.variants==null)return Yr(e,t?.class,t?.className);let{variants:r,defaultVariants:u}=a,d=Object.keys(r).map(f=>{let c=t?.[f],i=u?.[f];if(c===null)return null;let m=Jr(c)||Jr(i);return r[f][m]}),l=t&&Object.entries(t).reduce((f,c)=>{let[i,m]=c;return m===void 0||(f[i]=m),f},{}),n=a==null||(o=a.compoundVariants)===null||o===void 0?void 0:o.reduce((f,c)=>{let{class:i,className:m,...L}=c;return Object.entries(L).every(I=>{let[p,x]=I;return Array.isArray(x)?x.includes({...u,...l}[p]):{...u,...l}[p]===x})?[...f,i,m]:f},[]);return Yr(e,d,n,t?.class,t?.className)};function eu(){for(var e=0,a,t,o="";e<arguments.length;)(a=arguments[e++])&&(t=au(a))&&(o&&(o+=" "),o+=t);return o}function au(e){if(typeof e=="string")return e;for(var a,t="",o=0;o<e.length;o++)e[o]&&(a=au(e[o]))&&(t&&(t+=" "),t+=a);return t}var Lo="-";function ru(e){var a=Ss(e),t=e.conflictingClassGroups,o=e.conflictingClassGroupModifiers,r=o===void 0?{}:o;function u(l){var n=l.split(Lo);return n[0]===""&&n.length!==1&&n.shift(),uu(n,a)||Cs(l)}function d(l,n){var f=t[l]||[];return n&&r[l]?[].concat(f,r[l]):f}return{getClassGroupId:u,getConflictingClassGroupIds:d}}function uu(e,a){if(e.length===0)return a.classGroupId;var t=e[0],o=a.nextPart.get(t),r=o?uu(e.slice(1),o):void 0;if(r)return r;if(a.validators.length!==0){var u=e.join(Lo);return a.validators.find(function(d){var l=d.validator;return l(u)})?.classGroupId}}var tu=/^\[(.+)\]$/;function Cs(e){if(tu.test(e)){var a=tu.exec(e)[1],t=a?.substring(0,a.indexOf(":"));if(t)return"arbitrary.."+t}}function Ss(e){var a=e.theme,t=e.prefix,o={nextPart:new Map,validators:[]},r=vs(Object.entries(e.classGroups),t);return r.forEach(function(u){var d=u[0],l=u[1];mo(l,o,d,a)}),o}function mo(e,a,t,o){e.forEach(function(r){if(typeof r=="string"){var u=r===""?a:ou(a,r);u.classGroupId=t;return}if(typeof r=="function"){if(ys(r)){mo(r(o),a,t,o);return}a.validators.push({validator:r,classGroupId:t});return}Object.entries(r).forEach(function(d){var l=d[0],n=d[1];mo(n,ou(a,l),t,o)})})}function ou(e,a){var t=e;return a.split(Lo).forEach(function(o){t.nextPart.has(o)||t.nextPart.set(o,{nextPart:new Map,validators:[]}),t=t.nextPart.get(o)}),t}function ys(e){return e.isThemeGetter}function vs(e,a){return a?e.map(function(t){var o=t[0],r=t[1],u=r.map(function(d){return typeof d=="string"?a+d:typeof d=="object"?Object.fromEntries(Object.entries(d).map(function(l){var n=l[0],f=l[1];return[a+n,f]})):d});return[o,u]}):e}function lu(e){if(e<1)return{get:function(){},set:function(){}};var a=0,t=new Map,o=new Map;function r(u,d){t.set(u,d),a++,a>e&&(a=0,o=t,t=new Map)}return{get:function(d){var l=t.get(d);if(l!==void 0)return l;if((l=o.get(d))!==void 0)return r(d,l),l},set:function(d,l){t.has(d)?t.set(d,l):r(d,l)}}}var xo="!";function du(e){var a=e.separator||":",t=a.length===1,o=a[0],r=a.length;return function(d){for(var l=[],n=0,f=0,c,i=0;i<d.length;i++){var m=d[i];if(n===0){if(m===o&&(t||d.slice(i,i+r)===a)){l.push(d.slice(f,i)),f=i+r;continue}if(m==="/"){c=i;continue}}m==="["?n++:m==="]"&&n--}var L=l.length===0?d:d.substring(f),I=L.startsWith(xo),p=I?L.substring(1):L,x=c&&c>f?c-f:void 0;return{modifiers:l,hasImportantModifier:I,baseClassName:p,maybePostfixModifierPosition:x}}}function su(e){if(e.length<=1)return e;var a=[],t=[];return e.forEach(function(o){var r=o[0]==="[";r?(a.push.apply(a,t.sort().concat([o])),t=[]):t.push(o)}),a.push.apply(a,t.sort()),a}function fu(e){return{cache:lu(e.cacheSize),splitModifiers:du(e),...ru(e)}}var ws=/\s+/;function nu(e,a){var t=a.splitModifiers,o=a.getClassGroupId,r=a.getConflictingClassGroupIds,u=new Set;return e.trim().split(ws).map(function(d){var l=t(d),n=l.modifiers,f=l.hasImportantModifier,c=l.baseClassName,i=l.maybePostfixModifierPosition,m=o(i?c.substring(0,i):c),L=!!i;if(!m){if(!i)return{isTailwindClass:!1,originalClassName:d};if(m=o(c),!m)return{isTailwindClass:!1,originalClassName:d};L=!1}var I=su(n).join(":"),p=f?I+xo:I;return{isTailwindClass:!0,modifierId:p,classGroupId:m,originalClassName:d,hasPostfixModifier:L}}).reverse().filter(function(d){if(!d.isTailwindClass)return!0;var l=d.modifierId,n=d.classGroupId,f=d.hasPostfixModifier,c=l+n;return u.has(c)?!1:(u.add(c),r(n,f).forEach(function(i){return u.add(l+i)}),!0)}).reverse().map(function(d){return d.originalClassName}).join(" ")}function iu(){for(var e=arguments.length,a=new Array(e),t=0;t<e;t++)a[t]=arguments[t];var o,r,u,d=l;function l(f){var c=a[0],i=a.slice(1),m=i.reduce(function(L,I){return I(L)},c());return o=fu(m),r=o.cache.get,u=o.cache.set,d=n,n(f)}function n(f){var c=r(f);if(c)return c;var i=nu(f,o);return u(f,i),i}return function(){return d(eu.apply(null,arguments))}}function b(e){var a=function(o){return o[e]||[]};return a.isThemeGetter=!0,a}var pu=/^\[(?:([a-z-]+):)?(.+)\]$/i,ks=/^\d+\/\d+$/,bs=new Set(["px","full","screen"]),Ps=/^(\d+(\.\d+)?)?(xs|sm|md|lg|xl)$/,Ms=/\d+(%|px|r?em|[sdl]?v([hwib]|min|max)|pt|pc|in|cm|mm|cap|ch|ex|r?lh|cq(w|h|i|b|min|max))|\b(calc|min|max|clamp)\(.+\)|^0$/,Rs=/^-?((\d+)?\.?(\d+)[a-z]+|0)_-?((\d+)?\.?(\d+)[a-z]+|0)/;function $(e){return le(e)||bs.has(e)||ks.test(e)||ia(e)}function ia(e){return pe(e,"length",As)}function mu(e){return pe(e,"size",gu)}function Lu(e){return pe(e,"position",gu)}function xu(e){return pe(e,"url",Ds)}function _e(e){return pe(e,"number",le)}function le(e){return!Number.isNaN(Number(e))}function hu(e){return e.endsWith("%")&&le(e.slice(0,-1))}function Pe(e){return cu(e)||pe(e,"number",cu)}function y(e){return pu.test(e)}function Me(){return!0}function te(e){return Ps.test(e)}function Iu(e){return pe(e,"",Bs)}function pe(e,a,t){var o=pu.exec(e);return o?o[1]?o[1]===a:t(o[2]):!1}function As(e){return Ms.test(e)}function gu(){return!1}function Ds(e){return e.startsWith("url(")}function cu(e){return Number.isInteger(Number(e))}function Bs(e){return Rs.test(e)}function Cu(){var e=b("colors"),a=b("spacing"),t=b("blur"),o=b("brightness"),r=b("borderColor"),u=b("borderRadius"),d=b("borderSpacing"),l=b("borderWidth"),n=b("contrast"),f=b("grayscale"),c=b("hueRotate"),i=b("invert"),m=b("gap"),L=b("gradientColorStops"),I=b("gradientColorStopPositions"),p=b("inset"),x=b("margin"),C=b("opacity"),v=b("padding"),M=b("saturate"),A=b("scale"),D=b("sepia"),q=b("skew"),S=b("space"),U=b("translate"),J=function(){return["auto","contain","none"]},se=function(){return["auto","hidden","clip","visible","scroll"]},ma=function(){return["auto",y,a]},R=function(){return[y,a]},yo=function(){return["",$]},Ge=function(){return["auto",le,y]},vo=function(){return["bottom","center","left","left-bottom","left-top","right","right-bottom","right-top","top"]},We=function(){return["solid","dashed","dotted","double","none"]},wo=function(){return["normal","multiply","screen","overlay","darken","lighten","color-dodge","color-burn","hard-light","soft-light","difference","exclusion","hue","saturation","color","luminosity","plus-lighter"]},La=function(){return["start","end","center","between","around","evenly","stretch"]},De=function(){return["","0",y]},ko=function(){return["auto","avoid","all","avoid-page","page","left","right","column"]},Be=function(){return[le,_e]},ze=function(){return[le,y]};return{cacheSize:500,theme:{colors:[Me],spacing:[$],blur:["none","",te,y],brightness:Be(),borderColor:[e],borderRadius:["none","","full",te,y],borderSpacing:R(),borderWidth:yo(),contrast:Be(),grayscale:De(),hueRotate:ze(),invert:De(),gap:R(),gradientColorStops:[e],gradientColorStopPositions:[hu,ia],inset:ma(),margin:ma(),opacity:Be(),padding:R(),saturate:Be(),scale:Be(),sepia:De(),skew:ze(),space:R(),translate:R()},classGroups:{aspect:[{aspect:["auto","square","video",y]}],container:["container"],columns:[{columns:[te]}],"break-after":[{"break-after":ko()}],"break-before":[{"break-before":ko()}],"break-inside":[{"break-inside":["auto","avoid","avoid-page","avoid-column"]}],"box-decoration":[{"box-decoration":["slice","clone"]}],box:[{box:["border","content"]}],display:["block","inline-block","inline","flex","inline-flex","table","inline-table","table-caption","table-cell","table-column","table-column-group","table-footer-group","table-header-group","table-row-group","table-row","flow-root","grid","inline-grid","contents","list-item","hidden"],float:[{float:["right","left","none"]}],clear:[{clear:["left","right","both","none"]}],isolation:["isolate","isolation-auto"],"object-fit":[{object:["contain","cover","fill","none","scale-down"]}],"object-position":[{object:[].concat(vo(),[y])}],overflow:[{overflow:se()}],"overflow-x":[{"overflow-x":se()}],"overflow-y":[{"overflow-y":se()}],overscroll:[{overscroll:J()}],"overscroll-x":[{"overscroll-x":J()}],"overscroll-y":[{"overscroll-y":J()}],position:["static","fixed","absolute","relative","sticky"],inset:[{inset:[p]}],"inset-x":[{"inset-x":[p]}],"inset-y":[{"inset-y":[p]}],start:[{start:[p]}],end:[{end:[p]}],top:[{top:[p]}],right:[{right:[p]}],bottom:[{bottom:[p]}],left:[{left:[p]}],visibility:["visible","invisible","collapse"],z:[{z:["auto",Pe]}],basis:[{basis:ma()}],"flex-direction":[{flex:["row","row-reverse","col","col-reverse"]}],"flex-wrap":[{flex:["wrap","wrap-reverse","nowrap"]}],flex:[{flex:["1","auto","initial","none",y]}],grow:[{grow:De()}],shrink:[{shrink:De()}],order:[{order:["first","last","none",Pe]}],"grid-cols":[{"grid-cols":[Me]}],"col-start-end":[{col:["auto",{span:["full",Pe]},y]}],"col-start":[{"col-start":Ge()}],"col-end":[{"col-end":Ge()}],"grid-rows":[{"grid-rows":[Me]}],"row-start-end":[{row:["auto",{span:[Pe]},y]}],"row-start":[{"row-start":Ge()}],"row-end":[{"row-end":Ge()}],"grid-flow":[{"grid-flow":["row","col","dense","row-dense","col-dense"]}],"auto-cols":[{"auto-cols":["auto","min","max","fr",y]}],"auto-rows":[{"auto-rows":["auto","min","max","fr",y]}],gap:[{gap:[m]}],"gap-x":[{"gap-x":[m]}],"gap-y":[{"gap-y":[m]}],"justify-content":[{justify:["normal"].concat(La())}],"justify-items":[{"justify-items":["start","end","center","stretch"]}],"justify-self":[{"justify-self":["auto","start","end","center","stretch"]}],"align-content":[{content:["normal"].concat(La(),["baseline"])}],"align-items":[{items:["start","end","center","baseline","stretch"]}],"align-self":[{self:["auto","start","end","center","stretch","baseline"]}],"place-content":[{"place-content":[].concat(La(),["baseline"])}],"place-items":[{"place-items":["start","end","center","baseline","stretch"]}],"place-self":[{"place-self":["auto","start","end","center","stretch"]}],p:[{p:[v]}],px:[{px:[v]}],py:[{py:[v]}],ps:[{ps:[v]}],pe:[{pe:[v]}],pt:[{pt:[v]}],pr:[{pr:[v]}],pb:[{pb:[v]}],pl:[{pl:[v]}],m:[{m:[x]}],mx:[{mx:[x]}],my:[{my:[x]}],ms:[{ms:[x]}],me:[{me:[x]}],mt:[{mt:[x]}],mr:[{mr:[x]}],mb:[{mb:[x]}],ml:[{ml:[x]}],"space-x":[{"space-x":[S]}],"space-x-reverse":["space-x-reverse"],"space-y":[{"space-y":[S]}],"space-y-reverse":["space-y-reverse"],w:[{w:["auto","min","max","fit",y,a]}],"min-w":[{"min-w":["min","max","fit",y,$]}],"max-w":[{"max-w":["0","none","full","min","max","fit","prose",{screen:[te]},te,y]}],h:[{h:[y,a,"auto","min","max","fit"]}],"min-h":[{"min-h":["min","max","fit",y,$]}],"max-h":[{"max-h":[y,a,"min","max","fit"]}],"font-size":[{text:["base",te,ia]}],"font-smoothing":["antialiased","subpixel-antialiased"],"font-style":["italic","not-italic"],"font-weight":[{font:["thin","extralight","light","normal","medium","semibold","bold","extrabold","black",_e]}],"font-family":[{font:[Me]}],"fvn-normal":["normal-nums"],"fvn-ordinal":["ordinal"],"fvn-slashed-zero":["slashed-zero"],"fvn-figure":["lining-nums","oldstyle-nums"],"fvn-spacing":["proportional-nums","tabular-nums"],"fvn-fraction":["diagonal-fractions","stacked-fractons"],tracking:[{tracking:["tighter","tight","normal","wide","wider","widest",y]}],"line-clamp":[{"line-clamp":["none",le,_e]}],leading:[{leading:["none","tight","snug","normal","relaxed","loose",y,$]}],"list-image":[{"list-image":["none",y]}],"list-style-type":[{list:["none","disc","decimal",y]}],"list-style-position":[{list:["inside","outside"]}],"placeholder-color":[{placeholder:[e]}],"placeholder-opacity":[{"placeholder-opacity":[C]}],"text-alignment":[{text:["left","center","right","justify","start","end"]}],"text-color":[{text:[e]}],"text-opacity":[{"text-opacity":[C]}],"text-decoration":["underline","overline","line-through","no-underline"],"text-decoration-style":[{decoration:[].concat(We(),["wavy"])}],"text-decoration-thickness":[{decoration:["auto","from-font",$]}],"underline-offset":[{"underline-offset":["auto",y,$]}],"text-decoration-color":[{decoration:[e]}],"text-transform":["uppercase","lowercase","capitalize","normal-case"],"text-overflow":["truncate","text-ellipsis","text-clip"],indent:[{indent:R()}],"vertical-align":[{align:["baseline","top","middle","bottom","text-top","text-bottom","sub","super",y]}],whitespace:[{whitespace:["normal","nowrap","pre","pre-line","pre-wrap","break-spaces"]}],break:[{break:["normal","words","all","keep"]}],hyphens:[{hyphens:["none","manual","auto"]}],content:[{content:["none",y]}],"bg-attachment":[{bg:["fixed","local","scroll"]}],"bg-clip":[{"bg-clip":["border","padding","content","text"]}],"bg-opacity":[{"bg-opacity":[C]}],"bg-origin":[{"bg-origin":["border","padding","content"]}],"bg-position":[{bg:[].concat(vo(),[Lu])}],"bg-repeat":[{bg:["no-repeat",{repeat:["","x","y","round","space"]}]}],"bg-size":[{bg:["auto","cover","contain",mu]}],"bg-image":[{bg:["none",{"gradient-to":["t","tr","r","br","b","bl","l","tl"]},xu]}],"bg-color":[{bg:[e]}],"gradient-from-pos":[{from:[I]}],"gradient-via-pos":[{via:[I]}],"gradient-to-pos":[{to:[I]}],"gradient-from":[{from:[L]}],"gradient-via":[{via:[L]}],"gradient-to":[{to:[L]}],rounded:[{rounded:[u]}],"rounded-s":[{"rounded-s":[u]}],"rounded-e":[{"rounded-e":[u]}],"rounded-t":[{"rounded-t":[u]}],"rounded-r":[{"rounded-r":[u]}],"rounded-b":[{"rounded-b":[u]}],"rounded-l":[{"rounded-l":[u]}],"rounded-ss":[{"rounded-ss":[u]}],"rounded-se":[{"rounded-se":[u]}],"rounded-ee":[{"rounded-ee":[u]}],"rounded-es":[{"rounded-es":[u]}],"rounded-tl":[{"rounded-tl":[u]}],"rounded-tr":[{"rounded-tr":[u]}],"rounded-br":[{"rounded-br":[u]}],"rounded-bl":[{"rounded-bl":[u]}],"border-w":[{border:[l]}],"border-w-x":[{"border-x":[l]}],"border-w-y":[{"border-y":[l]}],"border-w-s":[{"border-s":[l]}],"border-w-e":[{"border-e":[l]}],"border-w-t":[{"border-t":[l]}],"border-w-r":[{"border-r":[l]}],"border-w-b":[{"border-b":[l]}],"border-w-l":[{"border-l":[l]}],"border-opacity":[{"border-opacity":[C]}],"border-style":[{border:[].concat(We(),["hidden"])}],"divide-x":[{"divide-x":[l]}],"divide-x-reverse":["divide-x-reverse"],"divide-y":[{"divide-y":[l]}],"divide-y-reverse":["divide-y-reverse"],"divide-opacity":[{"divide-opacity":[C]}],"divide-style":[{divide:We()}],"border-color":[{border:[r]}],"border-color-x":[{"border-x":[r]}],"border-color-y":[{"border-y":[r]}],"border-color-t":[{"border-t":[r]}],"border-color-r":[{"border-r":[r]}],"border-color-b":[{"border-b":[r]}],"border-color-l":[{"border-l":[r]}],"divide-color":[{divide:[r]}],"outline-style":[{outline:[""].concat(We())}],"outline-offset":[{"outline-offset":[y,$]}],"outline-w":[{outline:[$]}],"outline-color":[{outline:[e]}],"ring-w":[{ring:yo()}],"ring-w-inset":["ring-inset"],"ring-color":[{ring:[e]}],"ring-opacity":[{"ring-opacity":[C]}],"ring-offset-w":[{"ring-offset":[$]}],"ring-offset-color":[{"ring-offset":[e]}],shadow:[{shadow:["","inner","none",te,Iu]}],"shadow-color":[{shadow:[Me]}],opacity:[{opacity:[C]}],"mix-blend":[{"mix-blend":wo()}],"bg-blend":[{"bg-blend":wo()}],filter:[{filter:["","none"]}],blur:[{blur:[t]}],brightness:[{brightness:[o]}],contrast:[{contrast:[n]}],"drop-shadow":[{"drop-shadow":["","none",te,y]}],grayscale:[{grayscale:[f]}],"hue-rotate":[{"hue-rotate":[c]}],invert:[{invert:[i]}],saturate:[{saturate:[M]}],sepia:[{sepia:[D]}],"backdrop-filter":[{"backdrop-filter":["","none"]}],"backdrop-blur":[{"backdrop-blur":[t]}],"backdrop-brightness":[{"backdrop-brightness":[o]}],"backdrop-contrast":[{"backdrop-contrast":[n]}],"backdrop-grayscale":[{"backdrop-grayscale":[f]}],"backdrop-hue-rotate":[{"backdrop-hue-rotate":[c]}],"backdrop-invert":[{"backdrop-invert":[i]}],"backdrop-opacity":[{"backdrop-opacity":[C]}],"backdrop-saturate":[{"backdrop-saturate":[M]}],"backdrop-sepia":[{"backdrop-sepia":[D]}],"border-collapse":[{border:["collapse","separate"]}],"border-spacing":[{"border-spacing":[d]}],"border-spacing-x":[{"border-spacing-x":[d]}],"border-spacing-y":[{"border-spacing-y":[d]}],"table-layout":[{table:["auto","fixed"]}],caption:[{caption:["top","bottom"]}],transition:[{transition:["none","all","","colors","opacity","shadow","transform",y]}],duration:[{duration:ze()}],ease:[{ease:["linear","in","out","in-out",y]}],delay:[{delay:ze()}],animate:[{animate:["none","spin","ping","pulse","bounce",y]}],transform:[{transform:["","gpu","none"]}],scale:[{scale:[A]}],"scale-x":[{"scale-x":[A]}],"scale-y":[{"scale-y":[A]}],rotate:[{rotate:[Pe,y]}],"translate-x":[{"translate-x":[U]}],"translate-y":[{"translate-y":[U]}],"skew-x":[{"skew-x":[q]}],"skew-y":[{"skew-y":[q]}],"transform-origin":[{origin:["center","top","top-right","right","bottom-right","bottom","bottom-left","left","top-left",y]}],accent:[{accent:["auto",e]}],appearance:["appearance-none"],cursor:[{cursor:["auto","default","pointer","wait","text","move","help","not-allowed","none","context-menu","progress","cell","crosshair","vertical-text","alias","copy","no-drop","grab","grabbing","all-scroll","col-resize","row-resize","n-resize","e-resize","s-resize","w-resize","ne-resize","nw-resize","se-resize","sw-resize","ew-resize","ns-resize","nesw-resize","nwse-resize","zoom-in","zoom-out",y]}],"caret-color":[{caret:[e]}],"pointer-events":[{"pointer-events":["none","auto"]}],resize:[{resize:["none","y","x",""]}],"scroll-behavior":[{scroll:["auto","smooth"]}],"scroll-m":[{"scroll-m":R()}],"scroll-mx":[{"scroll-mx":R()}],"scroll-my":[{"scroll-my":R()}],"scroll-ms":[{"scroll-ms":R()}],"scroll-me":[{"scroll-me":R()}],"scroll-mt":[{"scroll-mt":R()}],"scroll-mr":[{"scroll-mr":R()}],"scroll-mb":[{"scroll-mb":R()}],"scroll-ml":[{"scroll-ml":R()}],"scroll-p":[{"scroll-p":R()}],"scroll-px":[{"scroll-px":R()}],"scroll-py":[{"scroll-py":R()}],"scroll-ps":[{"scroll-ps":R()}],"scroll-pe":[{"scroll-pe":R()}],"scroll-pt":[{"scroll-pt":R()}],"scroll-pr":[{"scroll-pr":R()}],"scroll-pb":[{"scroll-pb":R()}],"scroll-pl":[{"scroll-pl":R()}],"snap-align":[{snap:["start","end","center","align-none"]}],"snap-stop":[{snap:["normal","always"]}],"snap-type":[{snap:["none","x","y","both"]}],"snap-strictness":[{snap:["mandatory","proximity"]}],touch:[{touch:["auto","none","pinch-zoom","manipulation",{pan:["x","left","right","y","up","down"]}]}],select:[{select:["none","text","all","auto"]}],"will-change":[{"will-change":["auto","scroll","contents","transform",y]}],fill:[{fill:[e,"none"]}],"stroke-w":[{stroke:[$,_e]}],stroke:[{stroke:[e,"none"]}],sr:["sr-only","not-sr-only"]},conflictingClassGroups:{overflow:["overflow-x","overflow-y"],overscroll:["overscroll-x","overscroll-y"],inset:["inset-x","inset-y","start","end","top","right","bottom","left"],"inset-x":["right","left"],"inset-y":["top","bottom"],flex:["basis","grow","shrink"],gap:["gap-x","gap-y"],p:["px","py","ps","pe","pt","pr","pb","pl"],px:["pr","pl"],py:["pt","pb"],m:["mx","my","ms","me","mt","mr","mb","ml"],mx:["mr","ml"],my:["mt","mb"],"font-size":["leading"],"fvn-normal":["fvn-ordinal","fvn-slashed-zero","fvn-figure","fvn-spacing","fvn-fraction"],"fvn-ordinal":["fvn-normal"],"fvn-slashed-zero":["fvn-normal"],"fvn-figure":["fvn-normal"],"fvn-spacing":["fvn-normal"],"fvn-fraction":["fvn-normal"],rounded:["rounded-s","rounded-e","rounded-t","rounded-r","rounded-b","rounded-l","rounded-ss","rounded-se","rounded-ee","rounded-es","rounded-tl","rounded-tr","rounded-br","rounded-bl"],"rounded-s":["rounded-ss","rounded-es"],"rounded-e":["rounded-se","rounded-ee"],"rounded-t":["rounded-tl","rounded-tr"],"rounded-r":["rounded-tr","rounded-br"],"rounded-b":["rounded-br","rounded-bl"],"rounded-l":["rounded-tl","rounded-bl"],"border-spacing":["border-spacing-x","border-spacing-y"],"border-w":["border-w-s","border-w-e","border-w-t","border-w-r","border-w-b","border-w-l"],"border-w-x":["border-w-r","border-w-l"],"border-w-y":["border-w-t","border-w-b"],"border-color":["border-color-t","border-color-r","border-color-b","border-color-l"],"border-color-x":["border-color-r","border-color-l"],"border-color-y":["border-color-t","border-color-b"],"scroll-m":["scroll-mx","scroll-my","scroll-ms","scroll-me","scroll-mt","scroll-mr","scroll-mb","scroll-ml"],"scroll-mx":["scroll-mr","scroll-ml"],"scroll-my":["scroll-mt","scroll-mb"],"scroll-p":["scroll-px","scroll-py","scroll-ps","scroll-pe","scroll-pt","scroll-pr","scroll-pb","scroll-pl"],"scroll-px":["scroll-pr","scroll-pl"],"scroll-py":["scroll-pt","scroll-pb"]},conflictingClassGroupModifiers:{"font-size":["leading"]}}}var ho=iu(Cu);function Q(...e){return ho(fa(e))}var Cx=zr,Sx=Vr,Su=({...e})=>O.createElement(Va,{...e});Su.displayName=Va.displayName;var yu=O.forwardRef(({className:e,...a},t)=>O.createElement($a,{ref:t,className:Q("fixed inset-0 z-50 bg-foreground/80 dark:bg-background/80 backdrop-blur-sm data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0",e),...a}));yu.displayName=$a.displayName;var Fs=e=>e.target instanceof Element&&!!e.target.closest("[data-notifications]"),Ts=na("fixed left-[50%] top-[50%] z-50 grid w-full translate-x-[-50%] translate-y-[-50%] gap-4 border bg-background p-6 shadow-lg duration-200 data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0 data-[state=closed]:zoom-out-95 data-[state=open]:zoom-in-95 data-[state=closed]:slide-out-to-left-1/2 data-[state=closed]:slide-out-to-top-[48%] data-[state=open]:slide-in-from-left-1/2 data-[state=open]:slide-in-from-top-[48%] sm:rounded-lg md:w-full",{variants:{size:{xl:"max-w-2xl",lg:"max-w-xl",md:"max-w-lg",full:"max-w-full h-full"}},defaultVariants:{size:"md"}}),qs=O.forwardRef(({className:e,children:a,size:t,closeClassName:o,backdropClassName:r,onInteractOutside:u,...d},l)=>O.createElement(Su,null,O.createElement(yu,{className:r}),O.createElement(Xa,{ref:l,className:Q(Ts({size:t,className:e})),onInteractOutside:n=>{Fs(n)&&n.preventDefault(),u?.(n)},...d},a,O.createElement($r,{className:Q("absolute right-4 top-4 rounded-sm opacity-70 ring-offset-background transition-opacity hover:opacity-100 focus-visible:opacity-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none data-[state=open]:bg-accent data-[state=open]:text-muted-foreground",o)},O.createElement(Ne,{className:"h-4 w-4"}),O.createElement("span",{className:"sr-only"},"Close")))));qs.displayName=Xa.displayName;var Os=({className:e,...a})=>O.createElement("div",{className:Q("flex flex-col space-y-1.5 text-center sm:text-left",e),...a});Os.displayName="DialogHeader";var Es=({className:e,...a})=>O.createElement("div",{className:Q("flex flex-col-reverse sm:flex-row sm:justify-end sm:space-x-2",e),...a});Es.displayName="DialogFooter";var Us=O.forwardRef(({className:e,...a},t)=>O.createElement(ja,{ref:t,className:Q("text-lg font-semibold leading-none tracking-tight",e),...a}));Us.displayName=ja.displayName;var Hs=O.forwardRef(({className:e,...a},t)=>O.createElement(Ka,{ref:t,className:Q("text-sm text-muted-foreground",e),...a}));Hs.displayName=Ka.displayName;var ca=h(g());var Ns=na("inline-flex items-center justify-center rounded-md text-sm font-medium ring-offset-background transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 active:scale-[0.97]",{variants:{variant:{contained:"bg-primary text-primary-foreground hover:bg-primary/90 hover:shadow-sm",destructive:"bg-destructive text-destructive-foreground hover:bg-destructive/90",outline:"border border-input bg-background hover:bg-accent hover:text-accent-foreground",secondary:"bg-secondary text-secondary-foreground hover:bg-secondary/80",ghost:"hover:bg-accent hover:text-accent-foreground",link:"text-foreground underline decoration-muted-foreground underline-offset-4 hover:decoration-foreground dark:text-primary dark:no-underline dark:hover:underline dark:hover:decoration-primary"},size:{contained:"h-9 px-3 py-2",sm:"h-6 rounded-sm px-2 text-xs font-normal",lg:"h-11 rounded-md px-8",icon:"h-9 w-9 [&>svg]:size-[1.15rem]","icon-md":"h-7 w-7","icon-sm":"size-7 rounded-sm [&>svg]:size-3.5","icon-sm-2":"size-6 rounded-sm [&>svg]:size-3","icon-xs":"h-4 w-4 rounded-sm",xs:"h-6 rounded-sm px-1.5 text-xs"}},defaultVariants:{variant:"outline",size:"contained"}}),_s=ca.forwardRef(({className:e,variant:a,size:t,asChild:o=!1,...r},u)=>ca.createElement(o?Uo:"button",{className:Q(Ns({variant:a,size:t,className:e})),ref:u,...r}));_s.displayName="Button";function Px(e,a,{checkForDefaultPrevented:t=!0}={}){return function(r){if(e?.(r),t===!1||!r.defaultPrevented)return a?.(r)}}var vu=h(g(),1);function Gs(e,a){typeof e=="function"?e(a):e!=null&&(e.current=a)}function Io(...e){return a=>e.forEach(t=>Gs(t,a))}function Rx(...e){return(0,vu.useCallback)(Io(...e),e)}var K=h(g(),1);function Dx(e,a=[]){let t=[];function o(u,d){let l=(0,K.createContext)(d),n=t.length;t=[...t,d];function f(i){let{scope:m,children:L,...I}=i,p=m?.[e][n]||l,x=(0,K.useMemo)(()=>I,Object.values(I));return(0,K.createElement)(p.Provider,{value:x},L)}function c(i,m){let L=m?.[e][n]||l,I=(0,K.useContext)(L);if(I)return I;if(d!==void 0)return d;throw new Error(`\`${i}\` must be used within \`${u}\``)}return f.displayName=u+"Provider",[f,c]}let r=()=>{let u=t.map(d=>(0,K.createContext)(d));return function(l){let n=l?.[e]||u;return(0,K.useMemo)(()=>({[`__scope${e}`]:{...l,[e]:n}}),[l,n])}};return r.scopeName=e,[o,Ws(r,...a)]}function Ws(...e){let a=e[0];if(e.length===1)return a;let t=()=>{let o=e.map(r=>({useScope:r(),scopeName:r.scopeName}));return function(u){let d=o.reduce((l,{useScope:n,scopeName:f})=>{let i=n(u)[`__scope${f}`];return{...l,...i}},{});return(0,K.useMemo)(()=>({[`__scope${a.scopeName}`]:d}),[d])}};return t.scopeName=a.scopeName,t}var de=h(g(),1);var Re=h(g(),1);function go(e){let a=(0,Re.useRef)(e);return(0,Re.useEffect)(()=>{a.current=e}),(0,Re.useMemo)(()=>(...t)=>{var o;return(o=a.current)===null||o===void 0?void 0:o.call(a,...t)},[])}function qx({prop:e,defaultProp:a,onChange:t=()=>{}}){let[o,r]=zs({defaultProp:a,onChange:t}),u=e!==void 0,d=u?e:o,l=go(t),n=(0,de.useCallback)(f=>{if(u){let i=typeof f=="function"?f(e):f;i!==e&&l(i)}else r(f)},[u,e,r,l]);return[d,n]}function zs({defaultProp:e,onChange:a}){let t=(0,de.useState)(e),[o]=t,r=(0,de.useRef)(o),u=go(a);return(0,de.useEffect)(()=>{r.current!==o&&(u(o),r.current=o)},[o,r,u]),t}var pa=h(g(),1);function Ex(e){let a=(0,pa.useRef)({value:e,previous:e});return(0,pa.useMemo)(()=>(a.current.value!==e&&(a.current.previous=a.current.value,a.current.value=e),a.current.previous),[e])}var bu=h(g(),1);var wu=h(g(),1),ku=globalThis?.document?wu.useLayoutEffect:()=>{};function _x(e){let[a,t]=(0,bu.useState)(void 0);return ku(()=>{if(e){t({width:e.offsetWidth,height:e.offsetHeight});let o=new ResizeObserver(r=>{if(!Array.isArray(r)||!r.length)return;let u=r[0],d,l;if("borderBoxSize"in u){let n=u.borderBoxSize,f=Array.isArray(n)?n[0]:n;d=f.inlineSize,l=f.blockSize}else d=e.offsetWidth,l=e.offsetHeight;t({width:d,height:l})});return o.observe(e,{box:"border-box"}),()=>o.unobserve(e)}else t(void 0)},[e]),a}var Ae=h(g(),1),Pu=h(xa(),1);var F=h(g(),1);var So=(0,F.forwardRef)((e,a)=>{let{children:t,...o}=e,r=F.Children.toArray(t),u=r.find($s);if(u){let d=u.props.children,l=r.map(n=>n===u?F.Children.count(d)>1?F.Children.only(null):(0,F.isValidElement)(d)?d.props.children:null:n);return(0,F.createElement)(Co,Fe({},o,{ref:a}),(0,F.isValidElement)(d)?(0,F.cloneElement)(d,void 0,l):null)}return(0,F.createElement)(Co,Fe({},o,{ref:a}),t)});So.displayName="Slot";var Co=(0,F.forwardRef)((e,a)=>{let{children:t,...o}=e;return(0,F.isValidElement)(t)?(0,F.cloneElement)(t,{...Xs(o,t.props),ref:a?Io(a,t.ref):t.ref}):F.Children.count(t)>1?F.Children.only(null):null});Co.displayName="SlotClone";var Vs=({children:e})=>(0,F.createElement)(F.Fragment,null,e);function $s(e){return(0,F.isValidElement)(e)&&e.type===Vs}function Xs(e,a){let t={...a};for(let o in a){let r=e[o],u=a[o];/^on[A-Z]/.test(o)?r&&u?t[o]=(...l)=>{u(...l),r(...l)}:r&&(t[o]=r):o==="style"?t[o]={...r,...u}:o==="className"&&(t[o]=[r,u].filter(Boolean).join(" "))}return{...e,...t}}var js=["a","button","div","form","h2","h3","img","input","label","li","nav","ol","p","span","svg","ul"],jx=js.reduce((e,a)=>{let t=(0,Ae.forwardRef)((o,r)=>{let{asChild:u,...d}=o,l=u?So:a;return(0,Ae.useEffect)(()=>{window[Symbol.for("radix-ui")]=!0},[]),(0,Ae.createElement)(l,Fe({},d,{ref:r}))});return t.displayName=`Primitive.${a}`,{...e,[a]:t}},{});function Kx(e,a){e&&(0,Pu.flushSync)(()=>e.dispatchEvent(a))}export{Px as a,Io as b,Rx as c,Dx as d,go as e,qx as f,Ex as g,ku as h,_x as i,jx as j,Kx as k,Q as l,oe as m,Te as n,Uo as o,na as p,_s as q,Qa as r,Ja as s,Ya as t,et as u,at as v,tt as w,ot as x,rt as y,ut as z,lt as A,dt as B,st as C,ft as D,ge as E,Ce as F,ee as G,Se as H,nt as I,it as J,ct as K,pt as L,mt as M,Lt as N,xt as O,ht as P,It as Q,gt as R,Ct as S,St as T,yt as U,vt as V,wt as W,kt as X,ae as Y,bt as Z,Pt as _,Mt as $,Rt as aa,At as ba,Dt as ca,Bt as da,Ft as ea,Tt as fa,qt as ga,Ot as ha,ye as ia,Et as ja,Ut as ka,Ht as la,Nt as ma,_t as na,Gt as oa,Wt as pa,zt as qa,ve as ra,Vt as sa,$t as ta,Xt as ua,jt as va,Kt as wa,Zt as xa,Qt as ya,Jt as za,Yt as Aa,eo as Ba,ao as Ca,we as Da,ke as Ea,to as Fa,oo as Ga,ro as Ha,uo as Ia,be as Ja,lo as Ka,so as La,fo as Ma,no as Na,Ne as Oa,io as Pa,co as Qa,po as Ra,Pr as Sa,N as Ta,Qe as Ua,dr as Va,fe as Wa,ne as Xa,Ra as Ya,Aa as Za,Da as _a,Ee as $a,Ea as ab,zr as bb,Va as cb,$a as db,Xa as eb,Cx as fb,Sx as gb,qs as hb,Os as ib,Es as jb,Us as kb,Hs as lb};
/*! Bundled license information:

react/cjs/react-jsx-runtime.production.min.js:
  (**
   * @license React
   * react-jsx-runtime.production.min.js
   *
   * Copyright (c) Facebook, Inc. and its affiliates.
   *
   * This source code is licensed under the MIT license found in the
   * LICENSE file in the root directory of this source tree.
   *)

tslib/tslib.es6.js:
  (*! *****************************************************************************
  Copyright (c) Microsoft Corporation.
  
  Permission to use, copy, modify, and/or distribute this software for any
  purpose with or without fee is hereby granted.
  
  THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH
  REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY
  AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,
  INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM
  LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR
  OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR
  PERFORMANCE OF THIS SOFTWARE.
  ***************************************************************************** *)

lucide-react/dist/esm/shared/src/utils.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/defaultAttributes.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/Icon.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/createLucideIcon.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/arrow-down-from-line.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/arrow-left-from-line.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/arrow-right-from-line.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/arrow-up-from-line.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/blend.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/blocks.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/box.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/bug.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/camera.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/check.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/chevron-down.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/chevron-left.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/chevron-right.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/chromium.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/circle-arrow-up.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/circle-question-mark.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/circle-x.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/circle.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/cloud-off.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/copy-plus.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/copy.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/database.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/download.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/eraser.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/external-link.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/eye-off.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/eye.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/file-code-2.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/file-text.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/focus.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/gallery-horizontal-end.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/gallery-vertical-end.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/globe.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/grid-3x3.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/grip.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/hourglass.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/import.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/lightbulb.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/link.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/loader.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/log-in.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/log-out.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/lock.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/maximize.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/menu.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/message-circle-question-mark.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/minimize-2.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/minus.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/monitor-smartphone.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/monitor-x.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/monitor.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/mouse-pointer-2.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/move-up-right.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/palette.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/pen.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/play.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/plus.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/refresh-cw.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/rotate-ccw.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/rotate-cw.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/ruler-dimension-line.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/ruler.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/search.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/settings-2.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/settings.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/shield.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/square-dashed-kanban.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/square-dashed-mouse-pointer.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/square.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/tablet-smartphone.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/trash-2.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/trash.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/triangle-alert.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/twitter.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/type.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/upload.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/user.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/x.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/youtube.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/zoom-in.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/icons/zoom-out.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)

lucide-react/dist/esm/lucide-react.js:
  (**
   * @license lucide-react v0.545.0 - ISC
   *
   * This source code is licensed under the ISC license.
   * See the LICENSE file in the root directory of this source tree.
   *)
*/
