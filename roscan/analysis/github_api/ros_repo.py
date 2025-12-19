class ROSPackage:
    def __init__(self, ros_name, dev_status, last_update, github_url, ros_url, vcs_type, vcs_version, has_released, release_version):
        self.ros_name = ros_name
        self.dev_status = dev_status
        self.last_update = last_update
        self.github_url = github_url    # apigithub，repo_analysisimport_github_commit
        self.ros_url = ros_url
        self.vcs_type = vcs_type
        self.vcs_version = vcs_version
        self.has_released = has_released
        self.release_version = release_version
