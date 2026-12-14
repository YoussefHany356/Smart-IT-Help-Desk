# Smart IT Help Desk | CF321
Extract into a writable folder. Use Python 3.10+ with Tk. Double-click Start.cmd or run python main.py. No pip dependencies. Run python main.py --test for the five service routing checks. See test_results.txt for additional verified examples.

Students enter a short Arabic or English report. Staff can review, reroute and resolve it. New ticket starts a separate record. Save & infer updates the selected row, recalculating status. A manual service choice saved with a report teaches that normalized wording for later tickets on this computer. Corrections and ticket history stay in helpdesk.db. Use fictional examples for demonstrations.

The offline predictor uses word and trigram similarity, spelling and phrase matching. A prediction can be wrong. Unclear reports can be saved for review. The desktop reads the RDF/XML model and forward-chains the two-step OWL property chain to assign the team. Full consistency and equivalent-class reasoning use HermiT in Protege. Keep the model in RDF/XML.

## Demo
Open helpdesk.owl in Protege. Choose Reasoner > HermiT > Start reasoner. Use DL Query with Instances selected. See queries.txt. DemoTicket affects CampusWiFi, supported by NetworkTeam. The chain affectsService followed by supportedBy entails assignedTo. The existential restriction on affectsService also infers NetworkTicket. Replace CampusWiFi with UniversityLMS on DemoTicket, synchronize and repeat the queries. Expect E-LearningTeam and ApplicationTicket. Restore the original service for the next demo.
In the app, type wifi and save. Change the same report to project and save in automatic mode. Verify the team changes. Resolve closes a saved row. Export OWL creates a snapshot with the saved summary and affected service of CurrentTicket plus the reference ontology. Open it separately in Protege and run HermiT. Exported files may contain the student's report. The desktop reloads the model on save. Restart after editing available services.
