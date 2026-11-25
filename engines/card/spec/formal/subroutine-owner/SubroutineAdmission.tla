---- MODULE SubroutineAdmission ----
EXTENDS Section9

(* objects is the current board, with historical object incarnations removed.
   A granted definition names the recipient as its source. *)
SubroutineAdmission98(objects, owner, definition) ==
    /\ owner \in DOMAIN objects
    /\ SubroutineDefinitionValid98(definition, definition.syntax.id, owner)
    /\ SubroutineOwnerKindValid(objects[owner].kind, <<definition.syntax.id>>)

====
