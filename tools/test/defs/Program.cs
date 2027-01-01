using System; using System.IO; using System.Linq; using System.Reflection; using System.Xml.Linq; using System.Collections.Generic;
Console.OutputEncoding=new System.Text.UTF8Encoding(false); var d=args[0]; var mod=args[1]; var data=args[2]; var rt=Path.GetDirectoryName(typeof(object).Assembly.Location);
var map=Directory.GetFiles(rt,"*.dll").Concat(Directory.GetFiles(d,"*.dll")).Concat(Directory.GetFiles(Path.Combine(mod,"Assemblies"),"*.dll")).GroupBy(Path.GetFileName).Select(g=>g.First());
using var c=new MetadataLoadContext(new PathAssemblyResolver(map));
var a=c.LoadFromAssemblyPath(Path.Combine(d,"Assembly-CSharp.dll")); var m=c.LoadFromAssemblyPath(Path.Combine(mod,"Assemblies","WizardingWorld.dll"));
Type T(string n)=>m.GetType(n)??a.GetType(n)??a.GetType("Verse."+n)??a.GetType("RimWorld."+n);
IEnumerable<string> X(string p)=>Directory.GetFiles(p,"*.xml",SearchOption.AllDirectories);
var names=new HashSet<string>(); var parents=new HashSet<string>();
foreach(var f in X(data).Concat(X(Path.Combine(mod,"Defs")))) { try{ foreach(var e in XDocument.Load(f).Root.Elements()){ if(e.Element("defName")!=null)names.Add(e.Name+":"+e.Element("defName").Value.Trim()); if(e.Attribute("Name")!=null)parents.Add(e.Name+":"+e.Attribute("Name").Value);} }catch{} }
int bad=0,n=0; void Bad(string s){bad++;Console.WriteLine("BAD "+s);}
FieldInfo F(Type t,string k){ for(;t!=null;t=t.BaseType){var f=t.GetField(k,BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.DeclaredOnly)??t.GetFields(BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.DeclaredOnly).FirstOrDefault(q=>q.CustomAttributes.Any(z=>z.AttributeType.Name=="LoadAliasAttribute"&&(string)z.ConstructorArguments[0].Value==k)); if(f!=null)return f;} return null; }
bool IsDef(Type t){ for(;t!=null;t=t.BaseType) if(t.FullName=="Verse.Def")return true; return false; }
bool HasDef(Type t,string v){ return names.Any(q=>q.EndsWith(":"+v)&& (T(q.Split(':')[0]) is Type k) && (k==t||k.IsSubclassOf(t))); }
void Walk(XElement e,Type t,string p){ n++; if(e.Attribute("MayRequire")!=null)return;
 if(e.Attribute("Class")!=null){ t=T(e.Attribute("Class").Value); if(t==null){Bad(p+" class "+e.Attribute("Class").Value);return;} }
 if(t.FullName=="System.Type"){ if(T(e.Value.Trim())==null)Bad(p+" type "+e.Value); return; }
 if(IsDef(t)&&!e.HasElements){ if(!HasDef(t,e.Value.Trim()))Bad(p+" ref "+t.Name+" "+e.Value); return; }
 if(t.IsEnum){ if(!e.HasElements&&!Enum_(t,e.Value.Trim()))Bad(p+" enum "+e.Value); return; }
 if(t.IsGenericType&&t.Name.StartsWith("List")){ var g=t.GetGenericArguments()[0]; foreach(var x in e.Elements()){ if(x.Name=="li")Walk(x,g,p+"/li"); else if(x.Attribute("MayRequire")==null) { var df=g.GetFields().FirstOrDefault(q=>IsDef(q.FieldType)); if(df==null||!HasDef(df.FieldType,x.Name.LocalName))Bad(p+" key "+x.Name+" in "+g.Name);} } return; }
 foreach(var x in e.Elements()){ var f=F(t,x.Name.LocalName); if(f==null){Bad(p+"/"+x.Name+" not in "+t.Name);continue;} Walk(x,f.FieldType,p+"/"+x.Name); } }
bool Enum_(Type t,string v)=>v.Split(',').All(w=>t.GetFields().Any(q=>q.Name==w.Trim()));
foreach(var f in X(Path.Combine(mod,"Defs"))) foreach(var e in XDocument.Load(f).Root.Elements()){ var t=T(e.Name.LocalName); var pn=e.Attribute("ParentName")?.Value; if(pn!=null&&!parents.Contains(e.Name+":"+pn))Bad("parent "+pn); Walk(e,t,e.Element("defName").Value);
 foreach(var q in e.Descendants().Where(q=>q.Name=="texPath"||q.Name=="texturePath"||q.Name=="uiIconPath"||q.Name=="wornGraphicPath")){ var b=Path.Combine(mod,"Textures",q.Value); if(!q.Value.StartsWith("Things/")&&!q.Value.StartsWith("Terrain/")&&!File.Exists(b+".png")&&!File.Exists(b+"_south.png"))Bad("texture "+q.Value);} }
foreach(var f in X(Path.Combine(mod,"Defs"))) foreach(var e in XDocument.Load(f).Descendants("wornGraphicPath")) foreach(var s in new[]{"south","east","north"}){ var b=Path.Combine(mod,"Textures",e.Value); if(!File.Exists($"{b}_{s}.png")&&!new[]{"Male","Female","Thin","Fat","Hulk"}.All(z=>File.Exists($"{b}_{z}_{s}.png")))Bad("worn "+e.Value);}
Console.WriteLine($"checked {n} nodes, bad {bad}"); return bad>0?1:0;
