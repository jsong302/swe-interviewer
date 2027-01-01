import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** All jobs. A job is always added after everything it needs. */
class Jobs {
    private final Map<String, Job> byName = new LinkedHashMap<>();

    /** Returns the new job, or null if the name is taken or a need is unknown. */
    Job add(String name, List<String> needs) {
        if (byName.containsKey(name) || !byName.keySet().containsAll(needs)) {
            return null;
        }
        Job job = new Job(name, byName.size(), needs.stream().map(byName::get).toList());
        job.needs.forEach(need -> need.dependents.add(job));
        byName.put(name, job);
        return job;
    }

    Collection<Job> all() {
        return byName.values();
    }

    /** Returns null for an unknown name. */
    Job find(String name) {
        return byName.get(name);
    }
}
