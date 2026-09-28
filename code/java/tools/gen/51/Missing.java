/**
 * A name that is not on the class path. `Class.forName` answers with a checked exception
 * rather than a null, because the caller is expected to have a plan for the case where
 * the class is not there -- a plugin directory that is empty, a driver that was not
 * installed, an optional dependency that was not declared.
 */
public class Missing {
    public static void main(String[] args) throws ClassNotFoundException {
        Class.forName("com.example.Absent");
    }
}
