import java.util.List;

/** A record that cannot exist in an invalid state, and a builder that names its arguments. */
public record Query(String table, List<String> columns, String where,
                    String order, int limit, int offset) {

    public Query {
        if (table == null || table.isBlank()) {
            throw new IllegalArgumentException("table is required");
        }
        if (limit <= 0) {
            throw new IllegalArgumentException("limit must be positive, got " + limit);
        }
        if (offset < 0) {
            throw new IllegalArgumentException("offset must not be negative, got " + offset);
        }
        columns = List.copyOf(columns);
    }

    static Builder builder() { return new Builder(); }

    static final class Builder {
        private String table;
        private List<String> columns = List.of("*");
        private String where;
        private String order;
        private int limit = 50;
        private int offset;

        Builder table(String t) { this.table = t; return this; }
        Builder columns(String... c) { this.columns = List.of(c); return this; }
        Builder where(String w) { this.where = w; return this; }
        Builder order(String o) { this.order = o; return this; }
        Builder limit(int n) { this.limit = n; return this; }
        Builder offset(int n) { this.offset = n; return this; }

        Query build() { return new Query(table, columns, where, order, limit, offset); }
    }

    static void demo() {
        Runner.section("builder");
        Query defaults = builder().table("notes").build();
        Query explicit = builder().table("notes").columns("id", "title")
                .where("title like ?").order("created desc").limit(20).offset(40).build();
        System.out.println("defaults  : " + defaults);
        System.out.println("explicit  : " + explicit);

        int optional = 5;
        System.out.println("optional fields : " + optional
                + " -> constructors for every combination: " + (1 << optional));

        Query intended = builder().table("notes").limit(20).offset(40).build();
        Query swapped = new Query("notes", List.of("*"), null, null, 40, 20);
        System.out.println("intended  : " + intended);
        System.out.println("swapped   : " + swapped);
        System.out.println("the compiler accepted both : " + !intended.equals(swapped));
    }
}
