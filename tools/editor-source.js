// Bundled into swei/static/editor.js. Deliberately no autocomplete, linting or bracket closing.
import {EditorState, Compartment} from "@codemirror/state";
import {EditorView, keymap, lineNumbers, drawSelection, highlightActiveLine} from "@codemirror/view";
import {defaultKeymap, history, historyKeymap, indentWithTab} from "@codemirror/commands";
import {indentUnit, indentOnInput, syntaxHighlighting, HighlightStyle, bracketMatching} from "@codemirror/language";
import {pythonLanguage} from "@codemirror/lang-python";
import {javaLanguage} from "@codemirror/lang-java";
import {cppLanguage} from "@codemirror/lang-cpp";
import {LanguageSupport} from "@codemirror/language";
import {tags as t} from "@lezer/highlight";
const style = HighlightStyle.define([{tag:[t.keyword,t.modifier,t.controlKeyword,t.definitionKeyword],color:"var(--k1)"},{tag:[t.typeName,t.className],color:"var(--k2)"},{tag:[t.string,t.character],color:"var(--k3)"},{tag:[t.number,t.bool,t.null],color:"var(--k4)"},{tag:t.comment,color:"var(--k5)"}]);
export function create(parent, {doc="", lang="python", label="Code editor", onChange=()=>{}}={}) {
  const ro = new Compartment();
  const view = new EditorView({parent, state: EditorState.create({doc, extensions: [lineNumbers(), history(), drawSelection(), highlightActiveLine(), indentOnInput(), bracketMatching(), indentUnit.of("    "), EditorState.tabSize.of(4), syntaxHighlighting(style), new LanguageSupport({java:javaLanguage,cpp:cppLanguage}[lang]||pythonLanguage), keymap.of([...defaultKeymap, ...historyKeymap, indentWithTab]), EditorView.contentAttributes.of({"aria-label":label, spellcheck:"false", autocorrect:"off", autocapitalize:"off"}), ro.of(EditorState.readOnly.of(false)), EditorView.updateListener.of(u=>{if(u.docChanged)onChange(u.state.doc.toString())})]})});
  return {get:()=>view.state.doc.toString(), set:s=>view.dispatch({changes:{from:0,to:view.state.doc.length,insert:s}}), lock:b=>view.dispatch({effects:ro.reconfigure(EditorState.readOnly.of(b))}), focus:()=>view.focus(), destroy:()=>view.destroy()};
}
