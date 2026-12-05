----------------------------- MODULE Replay -----------------------------
EXTENDS Attempt
\* SPDX-License-Identifier: MIT
\* Decisions and expected public checkpoints come from the portable fixture.
CONSTANTS StartStrain, LocalPower, AlreadyUsed, Intervention, ReplyChoice,
          Source, LeaderContributes, GapChoice, Expected
ReplayInit == Init /\ strain0 = StartStrain /\ local = LocalPower /\ used0 = AlreadyUsed
ReplayNext ==
  /\ Next
  /\ (frame.pc = "Intervene" => frame'.plan = Intervention)
  /\ (frame.pc = "Reply" => frame'.reply = ReplyChoice)
  /\ (frame.pc = "Allocate" => frame'.slot = Source /\ frame'.leaderGives = LeaderContributes)
  /\ (frame.pc = "Check" /\ ~Met => frame'.result = GapChoice)
ReplaySpec == ReplayInit /\ [][ReplayNext]_vars /\ WF_vars(ReplayNext)
Projection == <<frame.ticks, frame.effort, frame.reserved, frame.responses, frame.strain,
                frame.used, frame.known, frame.waitRewind, frame.row, frame.itemReady,
                frame.key, frame.result, frame.award, frame.cleaned>>
Matches == <<frame.pc, Projection>> \in Expected
VisitsAll == \A point \in Expected : <>(frame.pc = point[1])
=========================================================================
