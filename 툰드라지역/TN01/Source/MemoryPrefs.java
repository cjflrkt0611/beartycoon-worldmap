import java.util.*;
import java.util.prefs.*;
/** Ephemeral preferences for headless WP; no Windows registry writes. */
public final class MemoryPrefs implements PreferencesFactory {
 static class Node extends AbstractPreferences {
  final Map<String,String> v=new HashMap<>(); final Map<String,Node> children=new HashMap<>();
  Node(Node parent,String name){super(parent,name);}
  protected void putSpi(String k,String s){v.put(k,s);} protected String getSpi(String k){return v.get(k);}
  protected void removeSpi(String k){v.remove(k);} protected void removeNodeSpi(){v.clear();}
  protected String[] keysSpi(){return v.keySet().toArray(new String[0]);} protected String[] childrenNamesSpi(){return children.keySet().toArray(new String[0]);}
  protected Node childSpi(String s){return children.computeIfAbsent(s,k->new Node(this,k));}
  protected void syncSpi(){} protected void flushSpi(){}
 }
 private final Node root=new Node(null,""); public Preferences systemRoot(){return root;} public Preferences userRoot(){return root;}
}
