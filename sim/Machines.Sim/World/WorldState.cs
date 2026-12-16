using System.Collections;
using System.Numerics;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text;

namespace Machines.Sim.World;

/// <summary>A field of the world a saved state leaves alone: what the match is built from anew (the game's data, the ground, its grid).</summary>
[AttributeUsage(AttributeTargets.Field)]
public sealed class KeptAttribute : Attribute;

/// <summary>A saved state cannot be put back into this version of the game (a part of the world it does not know, or lacks).</summary>
public sealed class StateMismatchException(string what) : Exception(what);

/// <summary>
/// A world as it stands between two ticks, as bytes, and put back into a world built the same way: the story's saved games
/// (user 2026-12-16: plain saves that restore the exact state and go on at the very place, instead of checkpoints). A
/// recording (Machines.Net's Replay) does the same by playing the match again from its start, which takes a minute for an
/// hour of it and goes wrong as soon as anything in the rules has changed since.
/// </summary>
/// <remarks>
/// Every object the world reaches is written field by field, whatever it is, so a new part of the simulation is saved
/// without a line here. What the match was built from is not written but named by its way from the world's roots
/// (<see cref="Anchors"/>): the game's data, the planet, the options, the chapter's script. A file names the fields of
/// each type: one that is gone since is read past, one that is new takes the value a fresh object has; where there is none
/// the state does not load (<see cref="StateMismatchException"/>) rather than come up broken.
/// </remarks>
public static class WorldState
{
    private const int Format = 1;

    private const BindingFlags Own = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;

    private static readonly ConditionalWeakTable<GameWorld, Lazy<Anchors>> AnchorsOf = [];

    /// <summary>
    /// Works out the names of what a world was built from, the slow part of its first save; may run on another thread, as
    /// nothing of it ever changes.
    /// </summary>
    public static void Prepare(GameWorld world) => _ = AnchorsFor(world);

    private static Anchors AnchorsFor(GameWorld world) => AnchorsOf.GetValue(world, w => new Lazy<Anchors>(() => new Anchors(w))).Value;

    /// <summary>The world as it stands; only between ticks.</summary>
    public static byte[] Save(GameWorld world) => new Writer(world, AnchorsFor(world)).Write();

    /// <summary>Puts a saved state into a world built the same way (the same map, players, options and seed), in place of its own.</summary>
    /// <exception cref="StateMismatchException">The state is of another version, and does not fit this one. The world is as it was.</exception>
    public static void Load(GameWorld world, byte[] state)
    {
        try
        {
            new Reader(world, AnchorsFor(world), state).Read();
        }
        catch (Exception e) when (e is EndOfStreamException or InvalidCastException or ArgumentException or KeyNotFoundException
                                      or TargetInvocationException or FormatException or OverflowException or IndexOutOfRangeException or InvalidOperationException)
        {
            throw new StateMismatchException(e.Message);
        }
    }

    // ---- types -----------------------------------------------------------------------------------------------------

    /// <summary>The fields of a type that are written, its bases' first: no delegates, nothing <see cref="KeptAttribute">kept</see>.</summary>
    private static FieldInfo[] FieldsOf(Type type)
    {
        lock (Fields)
        {
            if (Fields.TryGetValue(type, out var known))
                return known;
            var fields = new List<FieldInfo>();
            for (var t = type; t is not null && t != typeof(object) && t != typeof(ValueType); t = t.BaseType)
                fields.InsertRange(0, t.GetFields(Own).Where(f => !typeof(Delegate).IsAssignableFrom(f.FieldType) && !IsKept(f)).OrderBy(f => f.MetadataToken));
            return Fields[type] = [.. fields];
        }
    }

    private static readonly Dictionary<Type, FieldInfo[]> Fields = [];

    private static bool IsKept(FieldInfo field) => field.IsDefined(typeof(KeptAttribute));

    private static string NameOf(FieldInfo field) => field.DeclaringType!.Name + "." + field.Name;

    private static readonly Assembly[] Known =
        [typeof(GameWorld).Assembly, typeof(Import.Model.Race).Assembly, typeof(object).Assembly, typeof(SortedSet<>).Assembly, typeof(Vector2).Assembly];

    /// <summary>A type's name without versions, its arguments in brackets; only types of the game's own and the collections have one.</summary>
    private static string NameOf(Type type)
    {
        if (type.IsArray)
            return type.GetArrayRank() == 1 ? NameOf(type.GetElementType()!) + "*" : throw new NotSupportedException($"a saved world holds a {type}");
        if (!Known.Contains(type.Assembly))
            throw new NotSupportedException($"a saved world holds a {type}");
        return type.IsGenericType
            ? type.GetGenericTypeDefinition().FullName + "[" + string.Join(';', type.GetGenericArguments().Select(NameOf)) + "]"
            : type.FullName!;
    }

    private static Type TypeNamed(string name)
    {
        var at = 0;
        var type = Parse(name, ref at);
        return at == name.Length ? type : throw new StateMismatchException($"no type {name}");

        static Type Parse(string text, ref int at)
        {
            var end = text.AsSpan(at).IndexOfAny("[];*") is >= 0 and var found ? at + found : text.Length;
            var plain = text[at..end];
            at = end;
            var type = Known.Select(a => a.GetType(plain)).FirstOrDefault(t => t is not null) ?? throw new StateMismatchException($"no type {plain}");
            if (at < text.Length && text[at] == '[')
            {
                var arguments = new List<Type>();
                do
                {
                    at++;
                    arguments.Add(Parse(text, ref at));
                }
                while (text[at] == ';');
                at++;
                type = type.MakeGenericType([.. arguments]);
            }
            for (; at < text.Length && text[at] == '*'; at++)
                type = type.MakeArrayType();
            return type;
        }
    }

    private enum Shape : byte { Object, Array, List, Map, Set, Line, Stack, Boxed }

    private static Shape ShapeOf(Type type)
    {
        if (type.IsArray)
            return Shape.Array;
        if (type.IsValueType)
            return Shape.Boxed;
        if (CollectionOf(type) is { } collection)
        {
            var open = collection.GetGenericTypeDefinition();
            if (open == typeof(List<>))
                return Shape.List;
            if (open == typeof(Dictionary<,>) || open == typeof(SortedDictionary<,>))
                return Shape.Map;
            if (open == typeof(HashSet<>) || open == typeof(SortedSet<>))
                return Shape.Set;
            if (open == typeof(Queue<>))
                return Shape.Line;
            if (open == typeof(Stack<>))
                return Shape.Stack;
        }
        // Anything else of the runtime's would be written by its insides, which are not ours to rely on; its random numbers are.
        for (var t = type; t is not null && t != typeof(object); t = t.BaseType)
        {
            if (t.Assembly != typeof(GameWorld).Assembly && t.Assembly != typeof(Import.Model.Race).Assembly && t.FullName?.StartsWith("System.Random", StringComparison.Ordinal) != true)
                throw new NotSupportedException($"a saved world holds a {type}");
        }
        if (type.IsDefined(typeof(CompilerGeneratedAttribute)))
            throw new NotSupportedException($"a saved world holds a {type}");
        return Shape.Object;
    }

    /// <summary>The runtime's collection a type is, or is a kind of without anything of its own (PlayerMap).</summary>
    private static Type? CollectionOf(Type type)
    {
        for (var t = type; t is not null; t = t.BaseType)
        {
            if (t.IsGenericType && t.Namespace == "System.Collections.Generic")
                return t;
            if (t.GetFields(Own).Length > 0)
                return null;
        }
        return null;
    }

    /// <summary>What a list written as a collection expression is (the compiler's own read-only kinds): saved as an array.</summary>
    private static bool IsReadOnlyLiteral(Type type) => type.IsGenericType && type.Name.StartsWith("<>z__ReadOnly", StringComparison.Ordinal);

    /// <summary>How a collection orders or tells apart what it holds: as its kind does anyway, by ordinals, or by reference.</summary>
    private static byte ComparerOf(object collection)
    {
        var property = collection.GetType().GetProperty("Comparer")!;
        var comparer = property.GetValue(collection);
        if (ReferenceEquals(comparer, ReferenceEqualityComparer.Instance))
            return 2;
        if (Equals(comparer, property.GetValue(Activator.CreateInstance(collection.GetType()))))
            return 0;
        if (Equals(comparer, StringComparer.Ordinal))
            return 1;
        throw new NotSupportedException($"a saved world holds a {collection.GetType()} ordered by {comparer}");
    }

    private static object Collection(Type type, byte comparer)
    {
        if (comparer == 0)
            return Activator.CreateInstance(type)!;
        object with = comparer == 1 ? StringComparer.Ordinal : ReferenceEqualityComparer.Instance;
        var made = type.GetConstructors().First(c => c.GetParameters() is [var one] && one.Name == "comparer" && one.ParameterType.IsInstanceOfType(with));
        return made.Invoke([with]);
    }

    private sealed class ByReference : IEqualityComparer<object>
    {
        public static readonly ByReference Same = new();
        public new bool Equals(object? a, object? b) => ReferenceEquals(a, b);
        public int GetHashCode(object o) => RuntimeHelpers.GetHashCode(o);
    }

    // ---- what is named rather than written -------------------------------------------------------------------------

    /// <summary>
    /// Everything a world reaches through what it was built from, each object by the way to it from its root (a field, a place
    /// in a list, a key): the same in every world built alike, also in another run of the game.
    /// </summary>
    private sealed class Anchors
    {
        private readonly Dictionary<object, (object? Parent, string Step)> _found = new(ByReference.Same);
        private readonly Dictionary<string, object> _roots = [];

        public Anchors(GameWorld world)
        {
            Walk("world", world, deep: false);
            Walk("nav", world.Nav, deep: false);
            Walk("options", world.Options, deep: true);
            Walk("planet", world.Planet, deep: true);
            Walk("data", world.Data, deep: true);
            if (world.Story is { } story)
                Walk("script", story.Director.Script, deep: true);
        }

        public bool Holds(object o) => _found.ContainsKey(o);

        public string WayTo(object o)
        {
            var steps = new List<string>();
            for (var at = o; at is not null;)
            {
                var (parent, step) = _found[at];
                steps.Add(step);
                at = parent;
            }
            steps.Reverse();
            return string.Join('\n', steps);
        }

        public object At(string way)
        {
            var steps = way.Split('\n');
            if (!_roots.TryGetValue(steps[0], out var at))
                throw new StateMismatchException($"nothing at {way}");
            foreach (var step in steps.Skip(1))
                at = Steps(at).FirstOrDefault(s => s.Step == step).Value ?? throw new StateMismatchException($"nothing at {way.Replace('\n', '/')}");
            return at;
        }

        private void Walk(string name, object root, bool deep)
        {
            _roots[name] = root;
            if (!_found.TryAdd(root, (null, name)) || !deep)
                return;
            var open = new Queue<object>([root]);
            while (open.TryDequeue(out var at))
            {
                foreach (var (step, value) in Steps(at))
                {
                    if (_found.TryAdd(value, (at, step)))
                        open.Enqueue(value);
                }
            }
        }

        /// <summary>The objects one step from another; what a struct holds counts as its holder's.</summary>
        private static IEnumerable<(string Step, object Value)> Steps(object at)
        {
            var type = at.GetType();
            if (at is string or Delegate or MemberInfo)
                yield break;
            if (at is IDictionary map)
            {
                foreach (DictionaryEntry entry in map)
                {
                    foreach (var one in Through($"{{{entry.Key}}}", entry.Value))
                        yield return one;
                }
                yield break;
            }
            if (at is IEnumerable many && (type.IsArray || at is IList || type.Namespace?.StartsWith("System", StringComparison.Ordinal) == true || IsReadOnlyLiteral(type)))
            {
                if (type.IsArray && Plain(type.GetElementType()!))
                    yield break;
                var index = 0;
                foreach (var item in many)
                {
                    foreach (var one in Through($"[{index}]", item))
                        yield return one;
                    index++;
                }
                yield break;
            }
            foreach (var one in Held("", at))
                yield return one;
        }

        private static IEnumerable<(string Step, object Value)> Held(string step, object at)
        {
            foreach (var field in FieldsOf(at.GetType()))
            {
                if (Plain(field.FieldType))
                    continue;
                foreach (var one in Through($"{step}.{NameOf(field)}", field.GetValue(at)))
                    yield return one;
            }
        }

        private static IEnumerable<(string Step, object Value)> Through(string step, object? value)
        {
            if (value is null or string || Plain(value.GetType()))
                return [];
            return value.GetType().IsValueType ? Held(step, value) : [(step, value)];
        }

        private static bool Plain(Type type) => type.IsPrimitive || type.IsEnum || type == typeof(string) || type == typeof(Vector2) || type == typeof(Vector3) || type == typeof(Vector4)
            || typeof(Delegate).IsAssignableFrom(type);
    }

    // ---- writing ---------------------------------------------------------------------------------------------------

    private sealed class Writer(GameWorld world, Anchors anchors)
    {
        private readonly Dictionary<object, int> _ids = new(ByReference.Same);
        private readonly List<object> _objects = [];
        private readonly Dictionary<Type, int> _types = [];
        private readonly List<Type> _typeList = [];
        // The types written by their fields.
        private readonly HashSet<Type> _laid = [];
        private readonly Dictionary<string, int> _strings = [];
        private readonly List<string> _stringList = [];

        public byte[] Write()
        {
            // The plain objects' insides and the collections' apart: a collection is filled once the keys it sorts by stand.
            using MemoryStream head = new(), objects = new(), collections = new();
            using BinaryWriter index = new(head), plain = new(objects), filled = new(collections);
            Fields(plain, world, typeof(GameWorld));
            for (var at = 0; at < _objects.Count; at++)
            {
                var value = _objects[at];
                if (anchors.Holds(value))
                {
                    index.Write7BitEncodedInt(0);
                    index.Write7BitEncodedInt(String(anchors.WayTo(value)));
                    continue;
                }
                var type = value.GetType();
                if (IsReadOnlyLiteral(type))
                {
                    var items = ((IEnumerable)value).Cast<object?>().ToArray();
                    var array = Array.CreateInstance(type.GetGenericArguments()[0], items.Length);
                    for (var i = 0; i < items.Length; i++)
                        array.SetValue(items[i], i);
                    (value, type) = (array, array.GetType());
                }
                index.Write7BitEncodedInt(Type(type) + 1);
                switch (ShapeOf(type))
                {
                    case Shape.Object:
                        Fields(plain, value, type);
                        break;
                    case Shape.Boxed:
                        Value(plain, type, value);
                        break;
                    case Shape.Array:
                        var own = (Array)value;
                        index.Write7BitEncodedInt(own.Length);
                        var element = type.GetElementType()!;
                        if (element.IsPrimitive && element != typeof(char))
                        {
                            var bytes = new byte[Buffer.ByteLength(own)];
                            Buffer.BlockCopy(own, 0, bytes, 0, bytes.Length);
                            plain.Write7BitEncodedInt(bytes.Length);
                            plain.Write(bytes);
                        }
                        else
                        {
                            foreach (var item in own)
                                Value(plain, element, item);
                        }
                        break;
                    case Shape.Map:
                        index.Write(ComparerOf(value));
                        var (key, held) = (CollectionOf(type)!.GetGenericArguments()[0], CollectionOf(type)!.GetGenericArguments()[1]);
                        filled.Write7BitEncodedInt(((ICollection)value).Count);
                        foreach (DictionaryEntry entry in (IDictionary)value)
                        {
                            Value(filled, key, entry.Key);
                            Value(filled, held, entry.Value);
                        }
                        break;
                    case Shape.Set:
                        index.Write(ComparerOf(value));
                        goto default;
                    default:
                        var all = ((IEnumerable)value).Cast<object?>().ToList();
                        filled.Write7BitEncodedInt(all.Count);
                        foreach (var item in all)
                            Value(filled, CollectionOf(type)!.GetGenericArguments()[0], item);
                        break;
                }
            }
            // Writing the types' fields may name types (and strings) not met before.
            using var layouts = new MemoryStream();
            using var layout = new BinaryWriter(layouts);
            for (var at = 0; at < _typeList.Count; at++)
            {
                var type = _typeList[at];
                layout.Write7BitEncodedInt(String(NameOf(type)));
                var fields = _laid.Contains(type) ? FieldsOf(type) : [];
                layout.Write7BitEncodedInt(fields.Length);
                foreach (var field in fields)
                {
                    layout.Write7BitEncodedInt(String(NameOf(field)));
                    layout.Write7BitEncodedInt(Type(field.FieldType));
                }
            }
            using var file = new MemoryStream();
            using var writer = new BinaryWriter(file);
            writer.Write(Format);
            writer.Write(world.Checksum());
            writer.Write7BitEncodedInt(_stringList.Count);
            foreach (var text in _stringList)
                writer.Write(text);
            writer.Write7BitEncodedInt(_typeList.Count);
            writer.Write(layouts.ToArray());
            writer.Write7BitEncodedInt(_objects.Count);
            writer.Write(head.ToArray());
            foreach (var part in new[] { objects, collections })
            {
                writer.Write(checked((int)part.Length));
                writer.Write(part.ToArray());
            }
            var blocked = world.Nav.Blocked();
            writer.Write7BitEncodedInt(blocked.Count);
            foreach (var (cell, by) in blocked)
            {
                writer.Write7BitEncodedInt(cell);
                writer.Write7BitEncodedInt(by);
            }
            return file.ToArray();
        }

        private int String(string text)
        {
            if (!_strings.TryGetValue(text, out var at))
            {
                _strings[text] = at = _stringList.Count;
                _stringList.Add(text);
            }
            return at;
        }

        private int Type(Type type)
        {
            if (!_types.TryGetValue(type, out var at))
            {
                _types[type] = at = _typeList.Count;
                _typeList.Add(type);
            }
            return at;
        }

        private void Fields(BinaryWriter to, object of, Type type)
        {
            Type(type);
            _laid.Add(type);
            foreach (var field in FieldsOf(type))
                Value(to, field.FieldType, field.GetValue(of));
        }

        private void Value(BinaryWriter to, Type type, object? value)
        {
            if (Nullable.GetUnderlyingType(type) is { } inner)
            {
                to.Write(value is not null);
                if (value is not null)
                    Value(to, inner, value);
                return;
            }
            if (type.IsEnum)
            {
                to.Write7BitEncodedInt(String(value!.ToString()!));
                return;
            }
            switch (value)
            {
                case bool v when type == typeof(bool): to.Write(v); return;
                case int v when type == typeof(int): to.Write(v); return;
                case float v when type == typeof(float): to.Write(v); return;
                case long v when type == typeof(long): to.Write(v); return;
                case ulong v when type == typeof(ulong): to.Write(v); return;
                case uint v when type == typeof(uint): to.Write(v); return;
                case short v when type == typeof(short): to.Write(v); return;
                case ushort v when type == typeof(ushort): to.Write(v); return;
                case byte v when type == typeof(byte): to.Write(v); return;
                case sbyte v when type == typeof(sbyte): to.Write(v); return;
                case char v when type == typeof(char): to.Write((ushort)v); return;
                case double v when type == typeof(double): to.Write(v); return;
            }
            if (type == typeof(string))
            {
                to.Write7BitEncodedInt(value is string text ? String(text) + 1 : 0);
                return;
            }
            if (type.IsValueType)
            {
                Fields(to, value!, type);
                return;
            }
            if (value is null)
            {
                to.Write7BitEncodedInt(0);
                return;
            }
            if (value is Delegate)
                throw new NotSupportedException($"a saved world holds a {type}");
            if (!_ids.TryGetValue(value, out var id))
            {
                _objects.Add(value);
                _ids[value] = id = _objects.Count;
            }
            to.Write7BitEncodedInt(id);
        }
    }

    // ---- reading ---------------------------------------------------------------------------------------------------

    private sealed class Reader(GameWorld world, Anchors anchors, byte[] state)
    {
        private string[] _strings = [];
        private Type?[] _types = [];
        private string[] _typeNames = [];
        private (string Name, int Type)[][] _layouts = [];
        private object?[] _objects = [];
        private readonly Dictionary<Type, int> _typeIds = [];
        private readonly Dictionary<int, (FieldInfo?[] Read, FieldInfo[] Missing)> _plans = [];
        private Dictionary<Type, object?>? _single;
        private bool _changed;

        public void Read()
        {
            using var from = new BinaryReader(new MemoryStream(state));
            if (from.ReadInt32() != Format)
                throw new StateMismatchException("a state of another format");
            var checksum = from.ReadUInt64();
            _strings = Many(from, () => from.ReadString());
            var count = from.Read7BitEncodedInt();
            (_types, _typeNames, _layouts) = (new Type?[count], new string[count], new (string, int)[count][]);
            for (var i = 0; i < count; i++)
            {
                _typeNames[i] = _strings[from.Read7BitEncodedInt()];
                _layouts[i] = Many(from, () => (_strings[from.Read7BitEncodedInt()], from.Read7BitEncodedInt()));
                _types[i] = TypeNamed(_typeNames[i]);
                _typeIds[_types[i]!] = i;
            }
            // Every object first, empty, so that each can be pointed at; then what they hold.
            _objects = new object?[from.Read7BitEncodedInt() + 1];
            var own = new bool[_objects.Length];
            for (var id = 1; id < _objects.Length; id++)
            {
                var kind = from.Read7BitEncodedInt();
                if (kind == 0)
                {
                    _objects[id] = anchors.At(_strings[from.Read7BitEncodedInt()]);
                    continue;
                }
                own[id] = true;
                var type = _types[kind - 1]!;
                _objects[id] = ShapeOf(type) switch
                {
                    Shape.Array => Array.CreateInstance(type.GetElementType()!, from.Read7BitEncodedInt()),
                    Shape.Map or Shape.Set => Collection(type, from.ReadByte()),
                    Shape.Object or Shape.Boxed => RuntimeHelpers.GetUninitializedObject(type),
                    _ => Activator.CreateInstance(type),
                };
            }
            using var plain = new BinaryReader(new MemoryStream(from.ReadBytes(from.ReadInt32())));
            using var filled = new BinaryReader(new MemoryStream(from.ReadBytes(from.ReadInt32())));
            var blocked = Many(from, () => (from.Read7BitEncodedInt(), from.Read7BitEncodedInt()));
            // The world's own fields are put in last: until everything else is read, it stands as it was.
            var root = new List<(FieldInfo Field, object? Value)>();
            var plan = Plan(_typeIds[typeof(GameWorld)], typeof(GameWorld));
            for (var i = 0; i < plan.Read.Length; i++)
            {
                var value = Value(plain, _types[_layouts[_typeIds[typeof(GameWorld)]][i].Type]!);
                if (plan.Read[i] is { } field)
                    root.Add((field, value));
            }
            for (var id = 1; id < _objects.Length; id++)
            {
                if (!own[id])
                    continue;
                var value = _objects[id]!;
                var type = value.GetType();
                switch (ShapeOf(type))
                {
                    case Shape.Object:
                        Fill(plain, value, type);
                        break;
                    case Shape.Boxed:
                        _objects[id] = Value(plain, type);
                        break;
                    case Shape.Array:
                        var array = (Array)value;
                        var element = type.GetElementType()!;
                        if (element.IsPrimitive && element != typeof(char))
                        {
                            var bytes = plain.ReadBytes(plain.Read7BitEncodedInt());
                            Buffer.BlockCopy(bytes, 0, array, 0, bytes.Length);
                            break;
                        }
                        for (var i = 0; i < array.Length; i++)
                            array.SetValue(Value(plain, element), i);
                        break;
                }
            }
            for (var id = 1; id < _objects.Length; id++)
            {
                if (own[id])
                    Put(filled, _objects[id]!);
            }
            foreach (var (field, value) in root)
                field.SetValue(world, value);
            world.Nav.Block(blocked);
            if (!_changed && world.Checksum() != checksum)
                throw new StateMismatchException("the world put back is not the one saved");
        }

        private static T[] Many<T>(BinaryReader from, Func<T> one)
        {
            var all = new T[from.Read7BitEncodedInt()];
            for (var i = 0; i < all.Length; i++)
                all[i] = one();
            return all;
        }

        /// <summary>A collection filled with what it held, in the order it told it in.</summary>
        private void Put(BinaryReader from, object into)
        {
            var type = into.GetType();
            var shape = ShapeOf(type);
            if (shape is Shape.Object or Shape.Array or Shape.Boxed)
                return;
            var arguments = CollectionOf(type)!.GetGenericArguments();
            var count = from.Read7BitEncodedInt();
            switch (shape)
            {
                case Shape.Map:
                    for (var i = 0; i < count; i++)
                    {
                        var key = Value(from, arguments[0])!;
                        ((IDictionary)into).Add(key, Value(from, arguments[1]));
                    }
                    break;
                case Shape.List:
                    for (var i = 0; i < count; i++)
                        ((IList)into).Add(Value(from, arguments[0]));
                    break;
                default:
                    var add = type.GetMethod(shape switch { Shape.Line => "Enqueue", Shape.Stack => "Push", _ => "Add" }, [arguments[0]])!;
                    var items = new object?[count];
                    for (var i = 0; i < count; i++)
                        items[i] = Value(from, arguments[0]);
                    // A stack tells its newest first.
                    if (shape == Shape.Stack)
                        Array.Reverse(items);
                    foreach (var item in items)
                        add.Invoke(into, [item]);
                    break;
            }
        }

        /// <summary>The fields of a type as the file has them (null where one is gone), and the type's that the file lacks.</summary>
        private (FieldInfo?[] Read, FieldInfo[] Missing) Plan(int id, Type type)
        {
            if (_plans.TryGetValue(id, out var plan))
                return plan;
            var now = FieldsOf(type).ToDictionary(NameOf);
            var read = _layouts[id].Select(f => now.GetValueOrDefault(f.Name) is { } field && field.FieldType == _types[f.Type] ? field : null).ToArray();
            var missing = now.Values.Except(read).OfType<FieldInfo>().ToArray();
            _changed |= missing.Length > 0 || read.Any(f => f is null);
            return _plans[id] = (read, missing);
        }

        private void Fill(BinaryReader from, object into, Type type)
        {
            var id = _typeIds[type];
            var (read, missing) = Plan(id, type);
            if (missing.Length > 0)
                Default(into, type, missing);
            for (var i = 0; i < read.Length; i++)
            {
                var value = Value(from, _types[_layouts[id][i].Type]!);
                read[i]?.SetValue(into, value);
            }
        }

        /// <summary>Fields the saved object did not have yet: as a new object has them, or as the one of its kind in the fresh world has.</summary>
        private void Default(object into, Type type, FieldInfo[] missing)
        {
            if (missing.All(f => f.FieldType.IsValueType || MayBeNull(f)) && type.IsValueType)
                return;
            var like = !type.IsValueType && type.GetConstructor(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic, []) is { } make
                ? make.Invoke([]) : Single(type);
            foreach (var field in missing)
            {
                if (like is not null)
                    field.SetValue(into, field.GetValue(like));
                else if (!field.FieldType.IsValueType && !MayBeNull(field))
                    throw new StateMismatchException($"the state has no {NameOf(field)}");
            }
        }

        private static bool MayBeNull(FieldInfo field) => new NullabilityInfoContext().Create(field).WriteState != NullabilityState.NotNull;

        /// <summary>The only object of a type the fresh world holds through its fields (its story's run, say); null when there are more, or none.</summary>
        private object? Single(Type type)
        {
            if (_single is null)
            {
                _single = [];
                var seen = new HashSet<object>(ByReference.Same);
                var open = new Queue<object>([world]);
                while (open.TryDequeue(out var at))
                {
                    if (!seen.Add(at) || at is string || !ReferenceEquals(at, world) && anchors.Holds(at))
                        continue;
                    if (!_single.TryAdd(at.GetType(), at))
                        _single[at.GetType()] = null;
                    if (at.GetType().Assembly != typeof(GameWorld).Assembly)
                    {
                        if (at is IEnumerable many && !at.GetType().IsArray)
                        {
                            foreach (var item in many)
                            {
                                if (item is not null && !item.GetType().IsValueType)
                                    open.Enqueue(item);
                            }
                        }
                        continue;
                    }
                    foreach (var field in FieldsOf(at.GetType()))
                    {
                        if (!field.FieldType.IsValueType && field.GetValue(at) is { } value)
                            open.Enqueue(value);
                    }
                }
            }
            return _single.GetValueOrDefault(type);
        }

        private object? Value(BinaryReader from, Type type)
        {
            if (Nullable.GetUnderlyingType(type) is { } inner)
                return from.ReadBoolean() ? Value(from, inner) : null;
            if (type.IsEnum)
                return Enum.Parse(type, _strings[from.Read7BitEncodedInt()]);
            if (type.IsPrimitive)
                return System.Type.GetTypeCode(type) switch
                {
                    TypeCode.Boolean => from.ReadBoolean(),
                    TypeCode.Int32 => from.ReadInt32(),
                    TypeCode.Single => from.ReadSingle(),
                    TypeCode.Int64 => from.ReadInt64(),
                    TypeCode.UInt64 => from.ReadUInt64(),
                    TypeCode.UInt32 => from.ReadUInt32(),
                    TypeCode.Int16 => from.ReadInt16(),
                    TypeCode.UInt16 => from.ReadUInt16(),
                    TypeCode.Byte => from.ReadByte(),
                    TypeCode.SByte => from.ReadSByte(),
                    TypeCode.Char => (char)from.ReadUInt16(),
                    TypeCode.Double => from.ReadDouble(),
                    _ => throw new StateMismatchException($"a state holds a {type}"),
                };
            if (type == typeof(string))
                return from.Read7BitEncodedInt() is > 0 and var text ? _strings[text - 1] : null;
            if (type.IsValueType)
            {
                var made = RuntimeHelpers.GetUninitializedObject(type);
                Fill(from, made, type);
                return made;
            }
            return _objects[from.Read7BitEncodedInt()];
        }
    }
}
