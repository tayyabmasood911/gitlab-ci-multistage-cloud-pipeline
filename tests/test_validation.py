import os
import unittest
import yaml


class TestGitLabCIPipeline(unittest.TestCase):
    def setUp(self):
        self.root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.ci_file = os.path.join(self.root, ".gitlab-ci.yml")

    def test_core_files_exist(self):
        required = [
            "README.md",
            "Makefile",
            "SECURITY.md",
            ".gitattributes",
            ".gitlab-ci.yml",
            "Dockerfile",
            "package.json",
            "src/server.js",
            "tests/server.test.js",
            "templates/security-scans.gitlab-ci.yml",
            "k8s/staging/deployment.yaml",
            "k8s/staging/service.yaml",
            "k8s/staging/ingress.yaml",
            "k8s/production/deployment.yaml",
            "k8s/production/service.yaml",
            "k8s/production/ingress.yaml",
            "scripts/lint_gitlab_ci.py",
            "scripts/healthcheck.sh",
            "docs/architecture.svg",
        ]
        for f in required:
            p = os.path.join(self.root, f)
            self.assertTrue(os.path.exists(p), f"Required file '{f}' must exist")

    def test_no_failure_masks_in_gitlab_ci(self):
        with open(self.ci_file, "r", encoding="utf-8") as f:
            raw = f.read()
        self.assertNotIn("|| echo", raw, "Pipeline must not mask failures with '|| echo'")
        self.assertNotIn("|| true", raw, "Pipeline must not mask failures with '|| true'")

    def test_pipeline_stages_and_dind(self):
        with open(self.ci_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        stages = data.get("stages", [])
        expected = ["validate", "test", "security", "build", "deploy-staging", "deploy-production"]
        for s in expected:
            self.assertIn(s, stages)
        self.assertIn("cache", data)
        self.assertIn("docker_dind_build", data)
        self.assertEqual(data["deploy_to_production"].get("when"), "manual")

    def test_k8s_deployments_have_probes_and_wiring(self):
        for env in ["staging", "production"]:
            dep_path = os.path.join(self.root, f"k8s/{env}/deployment.yaml")
            svc_path = os.path.join(self.root, f"k8s/{env}/service.yaml")
            ing_path = os.path.join(self.root, f"k8s/{env}/ingress.yaml")
            with open(dep_path, "r", encoding="utf-8") as f:
                dep = yaml.safe_load(f)
            with open(svc_path, "r", encoding="utf-8") as f:
                svc = yaml.safe_load(f)
            with open(ing_path, "r", encoding="utf-8") as f:
                ing = yaml.safe_load(f)

            container = dep["spec"]["template"]["spec"]["containers"][0]
            self.assertIn("readinessProbe", container, env)
            self.assertIn("livenessProbe", container, env)
            self.assertEqual(svc["kind"], "Service", env)
            self.assertEqual(ing["kind"], "Ingress", env)
            backend = ing["spec"]["rules"][0]["http"]["paths"][0]["backend"]["service"]["name"]
            self.assertEqual(backend, svc["metadata"]["name"], env)

    def test_gitattributes_content(self):
        path = os.path.join(self.root, ".gitattributes")
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("* text=auto eol=lf", content)
        self.assertIn("Makefile linguist-vendored=true", content)


if __name__ == "__main__":
    unittest.main()
