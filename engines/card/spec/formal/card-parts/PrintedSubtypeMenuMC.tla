------------------------- MODULE PrintedSubtypeMenuMC -------------------------
EXTENDS Section2
Expected == [
    Identity |-> {"Bioroid", "Clone", "Corp", "Cyborg", "Department", "Digital", "Division", "G-mod", "Liability", "Megacorp", "Natural", "Police Department", "Stealth", "Subsidiary", "Unsubstantiated"},
    Agenda |-> {"Ambush", "Assassination", "Expansion", "Expendable", "Initiative", "Liability", "NEXT", "Psi", "Public", "Research", "Security", "Sensie", "Source"},
    Asset |-> {"Academic", "Advertisement", "Alliance", "Ambush", "Beanstalk", "Bioroid", "Cast", "Character", "Clone", "Corporation", "Deep Net", "Enforcer", "Executive", "Facility", "Government", "Hostile", "Industrial", "Liability", "Political", "Psi", "Region", "Research", "Ritzy", "Seedy", "Transaction"},
    Ice |-> {"AP", "Advertisement", "Ambush", "Barrier", "Bioroid", "Code Gate", "Deep Net", "Deflector", "Destroyer", "Expendable", "Grail", "Harmonic", "Liability", "Morph", "Mythic", "NEXT", "Observer", "Psi", "Sentry", "Tracer", "Trap"},
    Operation |-> {"Alliance", "Black Ops", "Condition", "Current", "Double", "Gray Ops", "Liability", "Lockdown", "Mandate", "Psi", "Reprisal", "Terminal", "Transaction", "Triple"},
    Upgrade |-> {"Academic", "Advertisement", "Alliance", "Ambush", "Beanstalk", "Bioroid", "Character", "Clone", "Enforcer", "Executive", "Expendable", "Facility", "Hostile", "Off-site", "Orgcrime", "Psi", "Region", "Ritzy", "Seedy", "Security Protocol", "Sysop", "Unorthodox"},
    Event |-> {"Condition", "Current", "Double", "Job", "Mod", "Orgcrime", "Priority", "Run", "Sabotage", "Stealth", "Terminal"},
    Hardware |-> {"Chip", "Companion", "Console", "Consumer-grade", "Cybernetic", "Gear", "Link", "Mod", "Stealth", "Vehicle", "Weapon"},
    Program |-> {"AI", "Caïssa", "Cloud", "Daemon", "Decoder", "Deep Net", "Deva", "Fracter", "Icebreaker", "Killer", "Stealth", "Trojan", "Virus", "Weapon"},
    Resource |-> {"Clan", "Clone", "Companion", "Connection", "Directive", "Genetics", "Government", "Job", "Link", "Location", "Remote", "Ritzy", "Sabotage", "Seedy", "Source", "Stealth", "Virtual"}
]
Choices == UNION {Expected[k] : k \in DOMAIN Expected}
VARIABLE kind
CheckMenu ==
    /\ DOMAIN Expected = CardTypes2
    /\ SubtypesByPrintedType = Expected
    /\ \A choice \in Choices \cup {"Unknown"} :
          SingleSubtypeChoiceAllowed(<<choice>>,kind) =
             (choice \in IF kind="Any" THEN Choices ELSE Expected[kind])
    /\ ~SingleSubtypeChoiceAllowed(<<>>,kind)
    /\ ~SingleSubtypeChoiceAllowed(<<"Virus","Virus">>,kind)
SubtypeSpec == kind \in CardTypes2 \cup {"Any"} /\ [][UNCHANGED kind]_kind
=============================================================================
