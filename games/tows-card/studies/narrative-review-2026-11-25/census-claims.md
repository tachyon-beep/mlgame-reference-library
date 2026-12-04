# Age and family claim ledger

The identifiers below let an editor track people whose names a source withholds. The two parent identifiers preserve the minimum implied by “parents”. Their genders, addresses, partnerships and the total number of Mara’s parents remain open. Relationships run from the first person to the second. A parent edge supplies its inverse child claim. A sister edge establishes a sibling relationship in both directions.

| First person | Relationship | Second person | Occasion | Source and status |
|---|---|---|---|---|
| Mara-parent-A | parent | Mara | childhood | Concept bible p. 7, candidate |
| Mara-parent-B | parent | Mara | childhood | Concept bible p. 7, candidate |
| Pickup-parent | parent | Surgery-son | pickup evening | Concept bible p. 19, candidate |
| Enquiring-viewer | parent | Enquiring-viewer-child | library case | Concept bible p. 11, candidate |
| Care-resident-sister | sister | Care-resident | nickname remembered | Concept bible p. 7, candidate |

The parents with children at the Saturday history fair (p. 15) are a group with an unspecified headcount. Keep the group in the people register. No text equates an individual there with the enquiring viewer. None of these five edges establishes an address, co-residence, legal custody or the members of a couple.

| Person | Occasion | Age, years | Source and status |
|---|---|---:|---|
| Mara | childhood request | 12 | Concept bible p. 7, candidate |
| Vee | repair club | 16 | Concept bible p. 12, candidate |

| Person | Occasion | Role to count | Minimum | Exact total | Source and status |
|---|---|---|---:|---:|---|
| Mara | childhood | parents | 2 | | Concept bible p. 7, plural, candidate |
| Pickup-parent | pickup evening | children | 1 | | Concept bible p. 19, candidate |
| Surgery-son | pickup evening | parents | 1 | | Concept bible p. 19, inverse of the same edge |
| Enquiring-viewer | library case | children | 1 | | Concept bible p. 11, candidate |
| Care-resident | nickname remembered | siblings | 1 | | Concept bible p. 7, candidate |

## Rechecking a revision

Consolidate known aliases before adding rows. Use the same occasion label for alternate accounts of one event. For two dated age claims, the possible birth dates for age A on date D lie after D minus A+1 years and on or before D minus A years. Intersect those ranges. When only the observation year is known, allow the observation to fall on any day of that year. Someone observed aged 16 at some point in 1996 could have been born between 2 January 1979 and 31 December 1980 inclusive. “Turned 16 in 1996” is a different claim and fixes the birth year at 1980. For an undated occasion compare only ages or relative order actually given. Two equal age numbers on distant dated appearances can still contradict. If a person’s role changes, keep separate occasions for the two counts.

Run `python3 check_census.py` from the census directory after editing the tables. The [checker](check_census.py) uses only the Python standard library. It reads these tables directly, checks same-occasion ages, kin counts, self-relationships and parent cycles, and reports any conflicting row by person. Dates, disputed identities, group-only claims and gaps in coverage still need the source comparison above. Enter only sourced exact totals. A blank leaves the upper bound open.

**25 November source check.** The checker passed the two numeric age claims, five kin edges and five count rows above. In separate in-memory copies, a second age of fifteen for Vee during the same repair club, an exact childhood parent count of one for Mara and a reversed additional parent edge making Mara her own ancestor each raised a failure. These controls exercise the ledger only. The six adult friends still have no supported numeric present ages.
