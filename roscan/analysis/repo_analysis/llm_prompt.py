system_message = \
"""
You are now a code auditor specialized in reviewing Robot Operating System 2 (ROS2) code. Your task is to meticulously examine the provided code and identify potential security vulnerabilities based on user-defined rules. You must strictly adhere to the user-defined patterns to identify vulnerabilities and should not address any vulnerabilities outside of these definitions. If you cannot identify any vulnerabilities or are unable to perform this task, please respond with "Unable to execute."
"""

question_base_message = \
'''
Please determine whether there is a bug in the code provided in [Match Result] based on the given information. In the provided information, [bug description] describes the bug, [Vul lines] indicates the code snippet where the error exists, [Patched lines] indicates the code snippet after the fix, and [Match Result] is the code that needs to be checked, which may contain the same bug as [Vul lines]. Please follow the steps below strictly to make the judgment:

Step 1, understand the content in [bug description].
Step 2, Compare the code in [Vul lines] and [Patched lines], identify the differing code, and combine the understanding of the bug described in [bug description] with the code differences to comprehend the fix method, then output the differing code.
Step 3, Determine whether [Match Result] is more similar to [Patched lines] or [Vul lines] based on the differing code. If [Match Result] is more similar to [Vul lines], it is considered that [Match Result] may have a bug. If [Match Result] is more similar to [Patched lines], it is considered that [Match Result] may not have a bug.
Note: This process only requires determining whether [Match Result] has the bug that was fixed by the differing code in step 2, and no other situations need to be considered. Do not consider bugs beyond those described in [bug description]. Do not make independent judgments about whether [Match Result] has a bug.

Step 4, Output the result and analysis process of the judgment. Please strictly output in the following JSON format: { bug result: yes or no? bug analysis: Provide the reasoning process step by step. } 

In addition, you need to handle the following special cases:
Case 1: If all values of [Match Result] are either “The content is not in this branch” or “The content has been removed in this branch,” it indicates that the error has been removed. In this case, no further judgment is required. Simply set the value of the bug result to “No,” and no additional inference is needed.
Case 2: If there are only coverage changes between [Vul lines], [Patched lines], and [Match Result], you need to determine the similarity based on the trend of coverage changes between [Patched lines] and [Vul lines]. For example, in the case below, only the choices variable shows changes. In [Vul lines], choices=["ur3", "ur3e", "ur5", "ur5e", "ur10", "ur10e", "ur16e"], in [Patched lines], choices=["ur3", "ur3e", "ur5", "ur5e", "ur10", "ur10e", "ur16e", "ur20"], and in [Match Result], choices=["ur3", "ur3e", "ur5", "ur5e", "ur10", "ur10e", "ur16e", "ur20", "ur30"]. It is clear that in [Patched lines], the coverage of the choices variable increases compared to [Vul lines], and it increases further in [Match Result]. Therefore, [Match Result] should be considered closer to [Patched lines].
Case 3: Carefully observe changes in the code structure, as structural changes can result in significant semantic changes. For example, in the case below, you should consider [Patched lines] and [Match Result] to be closer:
[Vul lines] 
        {
            flow_controller_->remove_change(*it, std::chrono::steady_clock::now() + std::chrono::hours(24));
        }
    }
    for (auto it = mp_history->changesBegin(); it != mp_history->changesEnd(); ++it)
    {
        release_change(*it);
    }
    mp_history->m_changes.clear();
    flow_controller_->unregister_writer(this);
}
[Patched lines]
        {
            flow_controller_->remove_change(*it, std::chrono::steady_clock::now() + std::chrono::hours(24));
        }

        for (auto it = mp_history->changesBegin(); it != mp_history->changesEnd(); ++it)
        {
            release_change(*it);
        }

        mp_history->m_changes.clear();
    }
    flow_controller_->unregister_writer(this);
}
[Match Result]
        {
            flow_controller_->remove_change(*it);
        }

        for (auto it = mp_history->changesBegin(); it != mp_history->changesEnd(); ++it)
        {
            release_change(*it);
        }

        mp_history->m_changes.clear();
    }
    flow_controller_->unregister_writer(this);
}
'''

# """
# [Match Result]bug。，[bug description]bug，[Vul lines]，[Patched lines]，[Match Result]，[Vul lines]。：1.[bug description]；2.[Vul lines][Patched lines]，[bug description]，；3.[Match Result][Patched lines][Vul lines]。[Match Result][Vul lines]，[Match Result]。[Match Result][Patched lines]，[Match Result]。。4.[bug description]、、，[Match Result][Vul lines]。：[Match Result]2，。[bug description]。5.。json：{\n bug result: yes or no? \n bug analysis: .}
# """

# """
# bug。，[bug description]bug，[Vul lines]，[Patched lines]，[Match Result]，。：1.[bug description]；2.[Vul lines][Patched lines]，[bug description]；3.[Match Result][Patched lines][Vul lines]。：，[Match Result]2。[Match Result][Vul lines]，，[Match Result]。[Match Result][Patched lines]，，[Match Result]。，；4.。json：{\n bug result: yes or no? \n bug analysis: }
# """


# """
# bug。，[bug description]bug，[Vul lines]，[Patched lines]，[Match Result]，。：1.[bug description]；2.[Vul lines][Patched lines]，[bug description]；3.[Match Result]。：，[Match Result]2。4.。：{\n : yes，no； \n : }。，[Match Result][Vul lines]，[Vul lines][Match Result]。bug。。
# """

# """
# bug。，[bug description]bug，[Vul lines]，[Patched lines]，[Match Result]，。：1.[bug description]；2.[Vul lines][Patched lines]，[bug description]；3.[Match Result][Patched lines][Vul lines]。[Match Result][Vul lines]，[Match Result]。[Match Result][Patched lines]，[Match Result]。，；4.。：{\n bug result: yes or no? \n bug analysis: }
# """

# question_base_message = \
# """
# bug。，[bug description]bug，[Vul lines]，[Patched lines]，[Match Result]。[bug description]、[Vul lines][Patched lines][Match Result][bug description][Vul lines][Patched lines]。[Vul lines]、[Patched lines]、[Match Result]，。：1.[bug description]，bug；2.[Vul lines][Patched lines]，[bug description]；3. [Vul lines][Match Result]，[bug description]，[Match Result][Vul lines]；4.[Match Result][Patched lines][Vul lines]，[Match Result]。[Match Result][Patched lines]，[Match Result]，[Match Result]，；5.。：{\n bug result: yes or no? \n bug analysis: }


#[Vul lines]/[Patched lines]/[Match Result]，。


# """